from capture import *

b=Capture()
# The first recording has all named checkpoints and image files. Recover its
# capture clock from the file timestamps after the disconnected stream.
files=sorted((OUT/'frames').glob('*.jpg'),key=lambda p:int(p.stem))
epoch=files[0].stat().st_mtime
b.frames=[{'t':p.stat().st_mtime-epoch,'file':'frames/'+p.name} for p in files]
b.frames.sort(key=lambda f:f['t'])
b.actions=json.loads((OUT/'actions-progress.json').read_text(encoding='utf-8'))
b.t0=time.monotonic()-(time.time()-epoch);b.recording=True
b.call('Page.startScreencast',{'format':'jpeg','quality':92,'maxWidth':1600,'maxHeight':1200,'everyNthFrame':2})
b.shot()
def finish():
    start=time.monotonic();last=0
    while True:
        s=b.js('({canvas:[document.querySelector(".canvas-stage canvas").width,document.querySelector(".canvas-stage canvas").height],workflow:document.querySelector(".workflow-status").innerText})')
        if s['workflow'].startswith('Hoàn tất'):break
        if time.monotonic()-start>600:raise RuntimeError('Target did not complete')
        if time.monotonic()-last>15:
            print('TARGET',s,flush=True);last=time.monotonic()
        time.sleep(.8)
    assert s['canvas']==[512,426]
    b.wait('window.__videoBatch.dpDone===0&&window.__videoBatch.energyDone===218112')
    assert b.state()['history']==127
    (OUT/'real-final-canvas.txt').write_text(b.js('document.querySelector(".canvas-stage canvas").toDataURL("image/png")'),encoding='utf-8')
def history():
    b.click_selector('.workflow-panel details summary');b.scroll('.workflow-panel details');assert b.state()['history']==127
def compare():b.click_selector('.comparison-disclosure summary');b.scroll('.comparison-disclosure')
def real_upload():
    b.scroll('.input-tools');b.click_selector('.input-tools summary');b.hover('.upload button');b.upload(ROOT/'testcases/real_images/test_01.jpg')
    b.wait('window.__videoInput.width===640&&window.__videoInput.height===426&&window.__videoBatch.dpDone===0');b.scroll('.main-panel')
def cancel():
    real_upload();b.value('input[aria-label="Kích thước đích"]',630);b.click('Thu nhỏ đến đích')
    b.wait('document.querySelector(".canvas-stage canvas").width<=639',60);b.click('Hủy')
    before=b.state()['canvas'];time.sleep(1);assert b.state()['canvas']==before;b.hover('.workflow-status')
try:
    # Include the earlier recorded resume and processing before reconnection.
    first_raw=next(a['rawEnd'] for a in b.actions if a['label']=='Target 512 and pause')
    finish();b.shot()
    b.actions.append({'cue':416.5,'duration':10.4,'label':'Resume - all 127 remaining deletions',
        'rawStart':first_raw,'rawEnd':time.monotonic()-b.t0,'focus':'wide','state':b.state()})
    b.cue(431.32,'Completed target and recomputed input',lambda:b.hover('.workflow-status'),.7)
    b.cue(435.84,'History has 127 task iterations',history,1.0)
    b.cue(438.2,'Export final PNG',lambda:(b.click('Tải PNG'),time.sleep(.6)),1.0)
    b.cue(443.9,'Comparison of original and methods',compare,1.2)
    b.cue(447.16,'Scale and center crop',lambda:b.hover('.compare-card:nth-child(3)'),.65)
    b.cue(452.0,'Seam result and changed background',lambda:b.hover('.compare-card:nth-child(2)'),.65)
    b.cue(457.46,'Qualitative single-image observation',lambda:b.hover('.comparison-disclosure'),.65)
    b.cue(427.24,'Separate cancellation example',cancel,3.4)
finally:
    b.stop();print('CAPTURE COMPLETE',len(b.frames),len(b.actions),flush=True)
