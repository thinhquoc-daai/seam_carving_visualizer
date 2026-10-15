from pathlib import Path
import sys, json, time, threading, base64, urllib.request, queue

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / '.work/voice_video'
sys.path.insert(0, str(ROOT / '.work/runtime/video-tools'))
import websocket

OBSERVER = r'''
window.__videoBatch = null; window.__videoInput = null; window.__videoRounds = []; window.__videoErrors = [];
const post = Worker.prototype.postMessage;
Worker.prototype.postMessage = function(m,...rest) {
  if(m.action==='start') {
    window.__videoInput = {width:m.image.width,height:m.image.height,mask:Array.from(m.image.mask),direction:m.direction};
    this.addEventListener('message', e=>{
      if(e.data.batch) {
        window.__videoBatch=e.data.batch;
        if(e.data.batch.phase==='done')window.__videoRounds.push({width:m.image.width,height:m.image.height,cost:e.data.batch.cost,direction:m.direction});
      }
      if(e.data.error)window.__videoErrors.push(e.data.error);
    });
  }
  return post.call(this,m,...rest);
};
'''

class Capture:
    def __init__(self,base_url='http://127.0.0.1:5173/',debug_port=9241):
        pages=json.load(urllib.request.urlopen(f'http://127.0.0.1:{debug_port}/json'))
        page=next(p for p in pages if p['type']=='page' and p['url'].startswith(base_url))
        self.ws=websocket.create_connection(page['webSocketDebuggerUrl'],suppress_origin=True,timeout=60)
        self.ws.settimeout(None)
        self.seq=0; self.lock=threading.Lock(); self.pending={}; self.frames=[]; self.recording=False
        self.alive=True; self.last_saved=-1; self.actions=[]; self.exceptions=[]
        threading.Thread(target=self.receive,daemon=True).start()
        self.call('Runtime.enable'); self.call('Page.enable')
    def send(self,method,params=None,want=True):
        with self.lock:
            self.seq+=1; sid=self.seq; q=queue.Queue()
            if want:self.pending[sid]=q
            self.ws.send(json.dumps({'id':sid,'method':method,'params':params or {}}))
        return sid,q
    def call(self,method,params=None):
        sid,q=self.send(method,params); m=q.get(timeout=40); self.pending.pop(sid,None)
        if 'error' in m:raise RuntimeError(m['error'])
        return m.get('result',{})
    def receive(self):
        while self.alive:
            try:m=json.loads(self.ws.recv())
            except Exception:return
            if m.get('id') in self.pending:self.pending[m['id']].put(m)
            if m.get('method')=='Runtime.exceptionThrown':self.exceptions.append(m['params'])
            if m.get('method')=='Page.screencastFrame':
                p=m['params']; self.send('Page.screencastFrameAck',{'sessionId':p['sessionId']},False)
                stamp=time.monotonic()-self.t0 if self.recording else 0
                if self.recording and stamp-self.last_saved>=.12:
                    self.last_saved=stamp
                    with self.lock:
                        name=f'frames/{len(self.frames):06d}.jpg'
                        (OUT/name).write_bytes(base64.b64decode(p['data']))
                        self.frames.append({'t':stamp,'file':name})
                        if len(self.frames)%100==0:
                            (OUT/'frames-progress.json').write_text(json.dumps(self.frames),encoding='utf-8')
    def js(self,expr):
        r=self.call('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True})
        if 'exceptionDetails' in r:raise RuntimeError(r['exceptionDetails'])
        return r['result'].get('value')
    def wait(self,expr,timeout=30):
        end=time.monotonic()+timeout
        while time.monotonic()<end:
            if self.js(expr):return
            time.sleep(.08)
        raise RuntimeError('Timeout '+expr)
    def setup(self):
        self.call('Emulation.setDeviceMetricsOverride',{'width':1600,'height':1200,'deviceScaleFactor':1,'mobile':False})
        self.call('Page.addScriptToEvaluateOnNewDocument',{'source':OBSERVER})
        self.call('Page.reload');time.sleep(.6)
        self.wait('document.readyState==="complete"&&!!document.querySelector("input[type=file]")')
        self.call('Browser.setDownloadBehavior',{'behavior':'allow','downloadPath':str(OUT/'downloads')})
        self.js(r'''(()=>{const p=document.createElement('div');p.id='video-pointer';p.style='position:fixed;left:250px;top:240px;width:18px;height:18px;border:3px solid #e9a524;border-radius:50%;background:#ffd54f50;z-index:99999;pointer-events:none;transition:left .22s ease,top .22s ease;box-shadow:0 0 0 2px #0008';document.body.append(p)})()''')
    def move(self,x,y):
        self.js(f"(()=>{{const p=document.querySelector('#video-pointer');p.style.left='{x-9}px';p.style.top='{y-9}px'}})()")
        time.sleep(.27)
        self.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':x,'y':y})
    def point(self,x,y):
        self.move(x,y)
        for kind in ['mousePressed','mouseReleased']:
            self.call('Input.dispatchMouseEvent',{'type':kind,'x':x,'y':y,'button':'left','buttons':1 if kind=='mousePressed' else 0,'clickCount':1})
        time.sleep(.13)
    def locate(self,selector,scroll=True):
        if scroll:
            self.js('(()=>{const e=document.querySelector('+json.dumps(selector)+');if(!e)throw Error("Missing selector");const r=e.getBoundingClientRect();if(r.top<8||r.bottom>innerHeight-12)e.scrollIntoView({block:"center",behavior:"smooth"})})()')
            time.sleep(.35)
        return self.js('(()=>{const e=document.querySelector('+json.dumps(selector)+');const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()')
    def click_selector(self,selector):self.point(**self.locate(selector))
    def click(self,label):
        # Exact text targets are derived from the inspected local UI.
        selector='button'
        self.js('(()=>{const e=[...document.querySelectorAll("button")].find(e=>e.textContent.trim()==='+json.dumps(label)+');if(!e||e.disabled)throw Error("Disabled or missing: "+'+json.dumps(label)+');e.dataset.videoTarget="yes"})()')
        try:self.click_selector('button[data-video-target="yes"]')
        finally:self.js('document.querySelector("[data-video-target]")?.removeAttribute("data-video-target")')
    def hover(self,selector):self.move(**self.locate(selector))
    def scroll(self,selector):
        self.js('document.querySelector('+json.dumps(selector)+').scrollIntoView({block:"start",behavior:"smooth"})');time.sleep(.55)
    def upload(self,path):
        node=self.call('DOM.getDocument')['root']['nodeId']
        node=self.call('DOM.querySelector',{'nodeId':node,'selector':'input[type=file]'})['nodeId']
        self.call('DOM.setFileInputFiles',{'nodeId':node,'files':[str(path)]})
        self.wait('window.__videoBatch?.dpDone===0&&window.__videoInput')
        time.sleep(.25)
    def value(self,selector,value):
        self.hover(selector)
        self.js('(()=>{const e=document.querySelector('+json.dumps(selector)+');Object.getOwnPropertyDescriptor(e.tagName==="SELECT"?HTMLSelectElement.prototype:HTMLInputElement.prototype,"value").set.call(e,'+json.dumps(str(value))+');e.dispatchEvent(new Event("input",{bubbles:true}));e.dispatchEvent(new Event("change",{bubbles:true}))})()')
        time.sleep(.2)
    def speed(self,n):self.value('.lesson-controls select',n)
    def step(self):
        before=self.js('window.__videoBatch.steps');self.click('Bước tiếp');self.wait('window.__videoBatch.steps>'+str(before))
        return self.js('window.__videoBatch')
    def to_source(self,source,extra=None,max_steps=70):
        for _ in range(max_steps):
            b=self.step();e=b['lastEvent']
            if e.get('execution',{}).get('source')==source and (not extra or extra(e)):return b
        raise RuntimeError('No checkpoint '+source)
    def pixel(self,x,y):
        self.locate('.canvas-stage canvas')
        r=self.js('(()=>{const c=document.querySelector(".canvas-stage canvas"),r=c.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,cw:c.width,ch:c.height}})()')
        self.point(r['x']+(x+.5)*r['w']/r['cw'],r['y']+(y+.5)*r['h']/r['ch'])
    def paint_row(self,y):
        self.locate('.canvas-stage canvas')
        r=self.js('(()=>{const c=document.querySelector(".canvas-stage canvas"),r=c.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,cw:c.width,ch:c.height}})()')
        yy=r['y']+(y+.5)*r['h']/r['ch'];x0=r['x']+.5*r['w']/r['cw'];x1=r['x']+(r['cw']-.5)*r['w']/r['cw']
        self.move(x0,yy);self.call('Input.dispatchMouseEvent',{'type':'mousePressed','x':x0,'y':yy,'button':'left','buttons':1,'clickCount':1})
        for i in range(1,17):
            x=x0+(x1-x0)*i/16;self.js(f"document.querySelector('#video-pointer').style.left='{x-9}px'")
            self.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':x,'y':yy,'button':'left','buttons':1});time.sleep(.025)
        self.call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':x1,'y':yy,'button':'left','buttons':0,'clickCount':1});time.sleep(.25)
    def state(self):
        return self.js('(()=>{const b=window.__videoBatch,i=window.__videoInput,c=document.querySelector(".canvas-stage canvas");return {input:i?{width:i.width,height:i.height,direction:i.direction,protected:i.mask.reduce((a,b)=>a+b,0)}:null,batch:b?{phase:b.phase,steps:b.steps,dpDone:b.dpDone,energyDone:b.energyDone,traceDone:b.traceDone,cost:b.cost,lastEvent:b.lastEvent}:null,canvas:c?[c.width,c.height]:null,workflow:document.querySelector(".workflow-status")?.innerText,history:document.querySelector(".removal-history")?.rows.length-1,errors:window.__videoErrors}})()')
    def shot(self):
        raw=self.call('Page.captureScreenshot',{'format':'jpeg','quality':95})['data']
        stamp=time.monotonic()-self.t0
        with self.lock:
            name=f'frames/{len(self.frames):06d}.jpg';(OUT/name).write_bytes(base64.b64decode(raw));self.frames.append({'t':stamp,'file':name})
        return stamp
    def start(self):
        (OUT/'frames').mkdir(exist_ok=True);(OUT/'downloads').mkdir(exist_ok=True)
        self.t0=time.monotonic();self.recording=True
        self.call('Page.startScreencast',{'format':'jpeg','quality':92,'maxWidth':1600,'maxHeight':1200,'everyNthFrame':2})
        self.shot()
    def cue(self,t,label,fn=None,duration=1.0,focus='wide'):
        print('CUE',t,label,flush=True);a=time.monotonic()-self.t0
        if fn:fn()
        time.sleep(.22);z=self.shot();state=self.state()
        self.actions.append({'cue':t,'duration':duration,'label':label,'rawStart':a,'rawEnd':z,'focus':focus,'state':state})
        (OUT/'actions-progress.json').write_text(json.dumps(self.actions,ensure_ascii=False,indent=2),encoding='utf-8')
        return state
    def stop(self):
        self.call('Page.stopScreencast');self.recording=False
        self.frames.sort(key=lambda f:f['t'])
        (OUT/'frames.json').write_text(json.dumps(self.frames),encoding='utf-8')
        (OUT/'actions.json').write_text(json.dumps(self.actions,ensure_ascii=False,indent=2),encoding='utf-8')
        (OUT/'runtime-exceptions.json').write_text(json.dumps(self.exceptions,ensure_ascii=False),encoding='utf-8')
        self.alive=False;self.ws.close()

if __name__=='__main__':
    b=Capture();b.setup();b.start();b.cue(0,'Layout inspection');b.stop()
