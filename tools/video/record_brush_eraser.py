"""Record genuine pointer strokes, then verify mask and DP results from Worker."""
from pathlib import Path
import sys,json,time,math,hashlib,base64,subprocess,bisect
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/video'))
import capture
OUT=ROOT/'.work/brush_eraser_video';OUT.mkdir(parents=True,exist_ok=True)
capture.OUT=OUT
# Observe original RGB and resulting seams without changing image/mask input.
capture.OBSERVER += r'''
const brushPost=Worker.prototype.postMessage;
Worker.prototype.postMessage=function(m,...rest){
 if(m.action==='start'){
  window.__brushRGB=Array.from(m.image.data);
  window.__brushSeam=new Array(m.image.height).fill(-1);
  this.addEventListener('message',e=>{for(const p of e.data.batch?.traceUpdates||[])window.__brushSeam[p.y]=p.x})
 }
 return brushPost.call(this,m,...rest);
};
'''
plan=json.loads((ROOT/'.work/full_voice_brush_demo/speech-plan.json').read_text(encoding='utf-8'))
blocks=[b for b in plan if b['label'].startswith('Brush and eraser')]
b=capture.Capture(debug_port=9242);b.setup();b.upload(ROOT/'public/samples/protection.png')
b.click_selector('button[aria-label="Phóng to ảnh hiển thị"]')
b.start();source_rgb=b.js('window.__brushRGB')
def hold_until(t):
 while time.monotonic()-b.t0<t:time.sleep(.1)
 b.shot()
def drag(x0,y0,x1,y1):
 b.locate('.canvas-stage canvas')
 r=b.js('(()=>{const c=document.querySelector(".canvas-stage canvas"),r=c.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,cw:c.width,ch:c.height}})()')
 def p(x,y):return (r['x']+(x+.5)*r['w']/r['cw'],r['y']+(y+.5)*r['h']/r['ch'])
 a=p(x0,y0);z=p(x1,y1);b.move(*a)
 b.call('Input.dispatchMouseEvent',{'type':'mousePressed','x':a[0],'y':a[1],'button':'left','buttons':1,'clickCount':1})
 for i in range(1,31):
  x=a[0]+(z[0]-a[0])*i/30;y=a[1]+(z[1]-a[1])*i/30
  b.js(f"(()=>{{const p=document.querySelector('#video-pointer');p.style.left='{x-9}px';p.style.top='{y-9}px'}})()")
  b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':x,'y':y,'button':'left','buttons':1});time.sleep(.05)
 b.call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':z[0],'y':z[1],'button':'left','buttons':0,'clickCount':1})
def mask(indices):
 b.wait('window.__videoBatch.dpDone===0&&JSON.stringify(window.__videoInput.mask.map((v,i)=>v?i:-1).filter(i=>i>=0))==='+json.dumps(json.dumps(indices,separators=(',',':'))))
def seam(expected):
 b.click('Xem một seam');b.wait('window.__videoBatch.phase==="done"',45)
 observed=b.js('window.__brushSeam');assert observed==expected,observed
def brush():
 b.click('Cọ vẽ');time.sleep(.6);drag(1,2,2,2);mask([9,10])
def erase():
 b.click('Tẩy');time.sleep(.6);drag(2,1.9,2,2.1);mask([9])
def clear():b.click('Xóa mask');mask([])
operations=[lambda:b.value('input[aria-label="Cỡ cọ"]',1),brush,
            lambda:seam([2,1,0,0,1]),erase,lambda:seam([3,3,2,2,1]),clear]
labels=['Công cụ Cọ vẽ và Tẩy · cỡ cọ 1 pixel','Cọ vẽ: giữ chuột và kéo · 2 pixel bảo vệ',
        'Chạy DP: seam tránh vùng vừa tô','Tẩy: kéo trên một phần vùng bảo vệ',
        'Chạy lại DP: pixel đã tẩy được mở lại','Xóa mask: gỡ toàn bộ vùng bảo vệ']
segments=[]
try:
 for index,(block,operation,label) in enumerate(zip(blocks,operations,labels)):
  start=time.monotonic()-b.t0;b.shot();operation();time.sleep(.3);state=b.state();b.shot()
  assert b.js('window.__brushRGB')==source_rgb,'RGB changed during mask tools'
  assert state['canvas']==[4,5] and not state['errors']
  info=json.loads((ROOT/f".work/full_voice_brush_demo/speech-{block['id']:02}.json").read_text())
  hold_until(start+math.ceil((info['durationSeconds']+.25)*30)/30)
  end=time.monotonic()-b.t0
  raw=b.call('Page.captureScreenshot',{'format':'png'})['data'];(OUT/f'checkpoint-{index+1:02}.png').write_bytes(base64.b64decode(raw))
  segments.append({'label':label,'blockId':block['id'],'start':start,'end':end,'state':state,
                   'mask':b.js('window.__videoInput.mask'),'seam':b.js('window.__brushSeam'),'rgbUnchanged':True})
  print('Recorded',index+1,label,state['input'],flush=True)
finally:b.stop()
assert len(segments)==6
sys.path.insert(0,str(ROOT/'.work/runtime/video-tools'))
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg,av
frames=json.loads((OUT/'frames.json').read_text());stamps=[f['t'] for f in frames]
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30)
small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
for index,segment in enumerate(segments):
 target=OUT/f'tool-{index+1:02}.mp4';duration=segment['end']-segment['start'];total=math.ceil(duration*30)
 with (OUT/f'encode-{index+1:02}.log').open('wb') as log:
  process=subprocess.Popen([ffmpeg,'-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x1200','-r','30','-i','-',
    '-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE,stderr=log)
  cached_index=-1;data=None
  for frame in range(total):
   at=segment['start']+frame/30;i=max(0,bisect.bisect_right(stamps,at)-1)
   if i!=cached_index:
    shot=Image.open(OUT/frames[i]['file']).convert('RGB')
    # Zoom actual left panel; preserve aspect ratio and every pointer transition.
    panel=shot.crop((0,310,720,1158)).resize((900,1060),Image.Resampling.LANCZOS)
    canvas=Image.new('RGB',(1600,1200),'#f4f5f7');canvas.paste(panel,(350,80))
    draw=ImageDraw.Draw(canvas);draw.text((40,24),segment['label'],font=font,fill='#173d37')
    draw.text((40,1152),'Ghi thao tác chuột thật · ảnh 4 × 5 · không đặt mask bằng nút preset',font=small,fill='#455c58')
    data=canvas.tobytes();cached_index=i
   process.stdin.write(data)
  process.stdin.close();assert process.wait()==0
 with av.open(str(target)) as c:count=sum(1 for _ in c.decode(video=0))
 assert count==total
 segment.update({'video':str(target.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'frames':count})
assets=ROOT/'docs/assets/brush_eraser_demo';assets.mkdir(parents=True,exist_ok=True)
import shutil
for i in range(1,7):shutil.copy2(OUT/f'checkpoint-{i:02}.png',assets/f'checkpoint-{i:02}.png')
assert not b.exceptions,b.exceptions
validation={'date':'2026-10-14','status':'PASS','method':'Chrome CDP screencast with actual pointer press/move/release',
 'frameSamples':len(frames),'allRGBUnchanged':True,'canvasSize':[4,5],'noRuntimeExceptions':True,
 'noPresetMaskAssignment':True,'segments':segments}
(assets/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
print('Brush/eraser footage verified',flush=True)
