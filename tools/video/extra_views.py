from capture import *

b=Capture();b.frames=json.loads((OUT/'frames.json').read_text());b.actions=json.loads((OUT/'actions.json').read_text(encoding='utf-8'))
b.t0=time.monotonic()-b.frames[-1]['t']-.4;b.recording=True
b.call('Page.startScreencast',{'format':'jpeg','quality':92,'maxWidth':1600,'maxHeight':1200,'everyNthFrame':2})
def small():
    b.scroll('.input-tools');b.click_selector('.input-tools summary');b.upload(ROOT/'testcases/images/IMG-05.png')
    b.wait('window.__videoInput.width===4&&window.__videoBatch.dpDone===0');b.scroll('.main-panel')
def boundary():
    small();b.click('Xem pixel');b.pixel(3,1);b.click('Xem DP chọn đường trên ảnh');b.wait('window.__videoBatch.dpDone===7')
    b.to_source('chosen = px;',lambda e:e['x']==3 and e['y']==1 and e['execution']['locals'].get('px')==3)
    assert len(b.state()['batch']['lastEvent']['decision']['predecessors'])==2
def maskview():
    b.click('Reset ảnh gốc');b.wait('window.__videoBatch.dpDone===0');b.value('input[aria-label="Cỡ cọ"]',1)
    b.click('Cọ vẽ');b.pixel(2,2);b.wait('window.__videoInput.mask.reduce((a,b)=>a+b,0)===1')
    b.click('Xem một seam');b.wait('document.querySelector(".workflow-status").innerText.startsWith("Hoàn tất")')
    b.click_selector('.view-controls label:nth-child(3) input')
def restoremask():b.click_selector('.view-controls label:nth-child(3) input')
def seamview():
    b.click('Reset ảnh gốc');b.wait('window.__videoBatch.dpDone===0');b.click('Xem pixel');b.click('Xem một seam')
    b.wait('document.querySelector(".workflow-status").innerText.startsWith("Hoàn tất")')
    b.click_selector('.view-controls label:nth-child(4) input')
def restoreseam():b.click_selector('.view-controls label:nth-child(4) input')
try:
    b.cue(164.6,'Right boundary has two predecessors',boundary,.55,focus='detail')
    b.cue(364.5,'Toggle mask display',maskview,.4)
    b.cue(365.2,'Restore mask display',restoremask,.4)
    b.cue(319.2,'Toggle seam display',seamview,.4)
    b.cue(319.85,'Restore seam display',restoreseam,.4)
    b.cue(383.4,'Zoom out and restore view',lambda:(b.click_selector('button[aria-label="Phóng to ảnh hiển thị"]'),b.click_selector('button[aria-label="Thu nhỏ ảnh hiển thị"]'),b.click_selector('.zoom-reset')),1.0)
finally:b.stop();print('EXTRA VIEWS COMPLETE',flush=True)
