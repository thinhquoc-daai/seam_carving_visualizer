"""Capture the report example without modifying the application or QA results."""
from pathlib import Path
import sys,json,time,base64,hashlib,urllib.request,websocket
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/assets'
sys.path.insert(0,str(ROOT/'qa'))
from reference import energy,solve
pages=json.load(urllib.request.urlopen('http://127.0.0.1:9239/json'))
page=next(p for p in pages if p['type']=='page' and p['url'].startswith('http://127.0.0.1:5173/'))
ws=websocket.create_connection(page['webSocketDebuggerUrl'],suppress_origin=True,timeout=30);seq=0
def call(method,params=None):
    global seq
    seq+=1;sid=seq;ws.send(json.dumps({'id':sid,'method':method,'params':params or {}}))
    while True:
        m=json.loads(ws.recv())
        if m.get('id')==sid:
            if 'error' in m:raise RuntimeError(m['error'])
            return m.get('result',{})
def js(expression):
    r=call('Runtime.evaluate',{'expression':expression,'returnByValue':True,'awaitPromise':True})
    if 'exceptionDetails' in r:raise RuntimeError(r['exceptionDetails'])
    return r['result'].get('value')
def wait(expression):
    end=time.monotonic()+30
    while time.monotonic()<end:
        if js(expression):return
        time.sleep(.08)
    raise RuntimeError('Timeout '+expression)
def click(label):
    assert js('(()=>{const b=[...document.querySelectorAll("button")].find(e=>e.textContent==='+json.dumps(label)+');if(!b||b.disabled)return false;b.click();return true})()')
    time.sleep(.1)
def shot(name,selector,component=False):
    js('document.querySelector('+json.dumps(selector)+').scrollIntoView({block:"start",behavior:"instant"})');time.sleep(.2)
    params={'format':'png','captureBeyondViewport':False}
    if component:
        r=js('(()=>{const r=document.querySelector('+json.dumps(selector)+').getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY,width:r.width,height:r.height,scale:1}})()')
        params.update({'clip':r,'captureBeyondViewport':True})
    (OUT/name).write_bytes(base64.b64decode(call('Page.captureScreenshot',params)['data']))
call('Runtime.enable');call('Page.enable')
call('Emulation.setDeviceMetricsOverride',{'width':1440,'height':1280,'deviceScaleFactor':1,'mobile':False})
call('Page.addScriptToEvaluateOnNewDocument',{'source':'''window.__reportBatch=null;window.__reportInput=null;
const post=Worker.prototype.postMessage;Worker.prototype.postMessage=function(m,...rest){if(m.action==='start'){window.__reportInput={width:m.image.width,height:m.image.height,data:Array.from(m.image.data),mask:Array.from(m.image.mask)};this.addEventListener('message',e=>{if(e.data.batch)window.__reportBatch=e.data.batch;});}return post.call(this,m,...rest);};'''})
call('Page.reload');time.sleep(.5);wait('!!document.querySelector("input[type=file]")')
node=call('DOM.getDocument')['root']['nodeId'];node=call('DOM.querySelector',{'nodeId':node,'selector':'input[type=file]'})['nodeId']
call('DOM.setFileInputFiles',{'nodeId':node,'files':[str(ROOT/'testcases/images/IMG-05.png')]})
wait('window.__reportInput?.width===4&&window.__reportBatch?.dpDone===0')
data=js('window.__reportInput');assert bytes(data['data'])==(ROOT/'testcases/data/IMG-05.rgba').read_bytes()
expected=json.loads((OUT/'example.json').read_text(encoding='utf-8'))
# Seek just before physical pixel (2,2), then pause after its actual D write.
js('document.querySelector(".canvas-stage canvas").scrollIntoView({block:"center",behavior:"instant"})')
r=js('(()=>{const c=document.querySelector(".canvas-stage canvas"),r=c.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}})()')
p={'x':r['x']+2.5*r['w']/4,'y':r['y']+2.5*r['h']/5}
call('Input.dispatchMouseEvent',{'type':'mousePressed',**p,'button':'left','buttons':1,'clickCount':1})
call('Input.dispatchMouseEvent',{'type':'mouseReleased',**p,'button':'left','buttons':0,'clickCount':1});time.sleep(.15)
click('Xem DP chọn đường trên ảnh');wait('window.__reportBatch?.dpDone===10')
for _ in range(100):
    before=js('window.__reportBatch.steps');click('Bước tiếp');wait('window.__reportBatch.steps>'+str(before))
    b=js('window.__reportBatch')
    if b['lastEvent']['execution']['source']=='this.dist[i] = this.energy[i] + best;':break
else:raise RuntimeError('No D checkpoint')
assert b['lastEvent']['x']==2 and b['lastEvent']['y']==2
assert b['lastEvent']['decision']['distanceWritten'] and not b['lastEvent']['decision']['parentWritten']
assert abs(b['lastEvent']['value']-expected['distance'][2][2])<1e-7
shot('demo-d-write.png','.execution-panel',True)
shot('demo-d-state.png','.dp-decision',True)
checkpoint=b
click('Bước tiếp');b=js('window.__reportBatch');assert b['lastEvent']['decision']['parentWritten']
shot('demo-parent-write.png','.execution-panel',True)
shot('demo-parent-state.png','.dp-decision',True)
click('Xem một seam');wait('document.querySelector(".workflow-status").innerText.includes("Hoàn tất")')
b=js('window.__reportBatch');assert abs(b['cost']-expected['vertical']['cost'])<1e-7
shot('demo-seam.png','.image-learning')
click('Xóa một seam');wait('document.querySelector(".canvas-stage canvas").width===3&&window.__reportBatch.dpDone===0')
rgba=js('(()=>{const c=document.querySelector(".canvas-stage canvas");return Array.from(c.getContext("2d").getImageData(0,0,c.width,c.height).data)})()')
assert hashlib.sha256(bytes(rgba)).hexdigest()==expected['rounds'][0]['rgbaSha256']
shot('demo-after-remove.png','.image-learning')
(OUT/'demo-validation.json').write_text(json.dumps({'status':'PASS','image':'IMG-05','rgbExact':True,'checkpoint':checkpoint,'cost':expected['vertical']['cost'],'afterRemoveRgbaSha256':hashlib.sha256(bytes(rgba)).hexdigest(),'screenshots':['demo-d-write.png','demo-parent-write.png','demo-seam.png','demo-after-remove.png']},ensure_ascii=False,indent=2),encoding='utf-8')
ws.close();print('Report example browser checks PASS')
