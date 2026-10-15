from capture import *

b=Capture();b.setup();b.start()
def checkpoint(source,x=None,y=None,px=None):
    return b.to_source(source,lambda e:(x is None or e['x']==x) and (y is None or e['y']==y) and (px is None or e['execution']['locals'].get('px')==px))
def restart():
    b.click('Làm lại');b.wait('window.__videoBatch.dpDone===0');b.speed(0)
def reset():
    b.click('Reset ảnh gốc');b.wait('window.__videoBatch.dpDone===0');b.click('Xem pixel')
def workflow_done():b.wait('document.querySelector(".workflow-status").innerText.startsWith("Hoàn tất")',45)
def mask_ready(n):b.wait(f'window.__videoInput.mask.reduce((a,b)=>a+b,0)==={n}&&window.__videoBatch.dpDone===0')
def choose_endpoint():
    b.speed(1)
    while b.js('window.__videoBatch.phase')=='dp':b.step()
    assert b.js('window.__videoBatch.dpDone')==20
    s=b.step();assert s['lastEvent']['x']==1 and s['lastEvent']['y']==4
    assert abs(s['cost']-1255.342965895559)<1e-8
def trace(i):
    s=b.step();assert s['lastEvent']['x']==[1,2,2,3,3][i] and s['lastEvent']['y']==4-i
def to_real():
    b.scroll('.input-tools');b.click_selector('.input-tools summary');b.hover('.upload button')
    b.upload(ROOT/'testcases/real_images/test_01.jpg');b.wait('window.__videoInput.width===640&&window.__videoInput.height===426&&window.__videoBatch.dpDone===0')
    b.scroll('.main-panel')
def target_start():
    b.value('input[aria-label="Kích thước đích"]',512);b.click('Thu nhỏ đến đích')
    b.wait('document.querySelector(".canvas-stage canvas").width<=637',60)
    b.click('Tạm dừng');time.sleep(.45)
    before=b.state();time.sleep(.45);after=b.state()
    assert before['canvas']==after['canvas'] and before['batch']['steps']==after['batch']['steps']
def target_finish():
    b.click('Tiếp tục');start=time.monotonic();last=0
    while True:
        s=b.state()
        if s['workflow'].startswith('Hoàn tất'):break
        if time.monotonic()-start>900:raise RuntimeError('Target timed out')
        if time.monotonic()-last>15:
            print('TARGET',round(time.monotonic()-start,1),s['canvas'],s['workflow'],flush=True);last=time.monotonic()
        time.sleep(.4)
    assert s['canvas']==[512,426] and s['history']==127
    b.wait('window.__videoBatch.dpDone===0&&window.__videoBatch.energyDone===218112');b.shot()
    (OUT/'real-final-canvas.txt').write_text(b.js('document.querySelector(".canvas-stage canvas").toDataURL("image/png")'),encoding='utf-8')
def history():
    b.click_selector('.workflow-panel details summary')
    b.scroll('.workflow-panel details');assert b.state()['history']==127
def compare():b.click_selector('.comparison-disclosure summary');b.scroll('.comparison-disclosure')
def cancel_branch():
    # This separate demonstration is labeled in the edit; it does not interrupt the completed 127-seam task.
    to_real();b.value('input[aria-label="Kích thước đích"]',630);b.click('Thu nhỏ đến đích')
    b.wait('document.querySelector(".canvas-stage canvas").width<=639',60);b.click('Hủy')
    before=b.state()['canvas'];time.sleep(1.0);assert b.state()['canvas']==before
    b.hover('.workflow-status')

try:
    b.cue(0,'Introduction - real sample UI',lambda:(b.click_selector('.sample-list button:nth-child(1)'),b.wait('window.__videoBatch?.dpDone===0'),b.scroll('.main-panel')),1.2)
    b.cue(18.7,'Why DP - overview',lambda:b.hover('.image-learning'),.7)
    b.cue(34.9,'Implementation - interface',lambda:b.hover('.source-code'),.7)
    b.cue(45.34,'Upload IMG-05',lambda:(b.scroll('.input-tools'),b.click_selector('.input-tools summary'),b.hover('.upload button'),b.upload(ROOT/'testcases/images/IMG-05.png'),b.scroll('.main-panel')),2.0)
    b.cue(49.6,'Select vertical',lambda:b.click('DP dọc'),.65)
    b.cue(57.12,'Inspect pixel 2 2',lambda:(b.click('Xem pixel'),b.pixel(2,2)),1.3)
    b.cue(60.4,'RGB of the selected pixel',lambda:b.hover('.pixel-preview'),.7,focus='detail')
    b.cue(83.74,'Seam definition on image',lambda:b.hover('.canvas-stage'),.7)
    b.cue(96.14,'Energy map',lambda:b.click_selector('.view-controls label:nth-child(2) input'),.8)
    b.cue(119.3,'Energy ready, D empty',lambda:b.hover('.algorithm-progress'),.7)
    b.cue(125.58,'Begin instruction stepping',lambda:(b.click_selector('.view-controls label:nth-child(2) input'),b.speed(0),b.step()),1.1)
    b.cue(128.3,'Highlighted source checkpoint',lambda:b.hover('.source-code .lit'),.65)
    b.cue(130.76,'Cumulative D table',lambda:b.hover('.dp-grid-title'),.65,focus='detail')
    b.cue(148.06,'First-row D equals E',lambda:checkpoint('this.dist[i] = this.energy[i] + best;',0,0),1.0,focus='detail')
    for x,t in [(1,150.8),(2,153.5),(3,156.1)]:
        b.cue(t,'Initialize row-zero column '+str(x),lambda x=x:checkpoint('this.dist[i] = this.energy[i] + best;',x,0),.9,focus='detail')
    b.cue(162.54,'Left boundary',lambda:checkpoint('const value = this.dist[(y - 1) * w + px];',0,1,0),.9,focus='detail')
    b.cue(166.38,'Row-major order',lambda:b.hover('.grid'),.65,focus='detail')
    b.cue(173.10,'First cell of row one',lambda:b.hover('.dp-step-details'),.65,focus='detail')
    b.cue(176.18,'Read D predecessor 396.9',lambda:b.hover('.dp-predecessors'),.65,focus='detail')
    b.cue(178.7,'Read D predecessor 384.0',lambda:checkpoint('const value = this.dist[(y - 1) * w + px];',0,1,1),.9,focus='detail')
    b.cue(181.56,'Write D 682.6',lambda:checkpoint('this.dist[i] = this.energy[i] + best;',0,1),1.0,focus='detail')
    b.cue(188.28,'Save first-cell parent',lambda:checkpoint('this.parent[i] = chosen;',0,1),.65,focus='detail')
    b.cue(192.26,'Restart current input',restart,.85)
    b.cue(193.5,'Choose observation pixel',lambda:(b.click('Xem pixel'),b.pixel(2,2)),1.0)
    b.cue(196.86,'Seek before pixel 2 2',lambda:(b.click('Xem DP chọn đường trên ảnh'),b.wait('window.__videoBatch.dpDone===10')),1.1)
    b.cue(203.56,'Start selected-cell decision',lambda:checkpoint('for (let px = Math.max(0, x - 1); px <= Math.min(w - 1, x + 1); px++) {',2,2,1),1.0,focus='detail')
    b.cue(206.18,'Read left cost 583.0',lambda:checkpoint('chosen = px;',2,2,1),1.0,focus='detail')
    b.cue(209.44,'Choose middle cost 577.6',lambda:checkpoint('chosen = px;',2,2,2),1.0,focus='detail')
    b.cue(214.34,'Choose right cost 496.3',lambda:checkpoint('chosen = px;',2,2,3),1.0,focus='detail')
    s=b.cue(223.22,'Write D 697.3 before parent',lambda:checkpoint('this.dist[i] = this.energy[i] + best;',2,2),1.0,focus='detail')
    assert s['batch']['lastEvent']['decision']['distanceWritten'] and not s['batch']['lastEvent']['decision']['parentWritten']
    b.cue(230.92,'Write parent 3 1',lambda:checkpoint('this.parent[i] = chosen;',2,2),.65,focus='detail')
    b.cue(236.76,'Partial optimal path',lambda:b.hover('.canvas-stage'),.7)
    b.cue(243.62,'Construction - corrected checkpoints',lambda:b.hover('.source-code .lit'),.65)
    b.cue(262.02,'Overlapping subproblems',lambda:b.hover('.dp-predecessors'),.7,focus='detail')
    b.cue(279.4,'DP visits each pixel',lambda:b.hover('.grid'),.7,focus='detail')
    b.cue(291.78,'Run current session',lambda:b.click('Chạy lượt này'),.7)
    b.cue(293.8,'Pause current session',lambda:b.click('Tạm dừng lượt này'),.7)
    b.cue(296.0,'Continue in pixel mode',lambda:(b.speed(1),b.click('Chạy lượt này'),time.sleep(.36),b.click('Tạm dừng lượt này')),1.0)
    b.cue(301.10,'Completed table and minimum endpoint',choose_endpoint,1.1,focus='detail')
    for i,t in enumerate([307.78,309.12,310.43,311.77,313.1]):
        b.cue(t,'Backtrack '+str(i),lambda i=i:trace(i),.65,focus='detail')
    b.cue(313.86,'Full optimal vertical seam',lambda:b.hover('.canvas-stage'),.7)
    b.cue(324.40,'Delete vertical seam',lambda:(b.click('Xóa một seam'),b.wait('document.querySelector(".canvas-stage canvas").width===3&&window.__videoBatch.dpDone===0')),1.4)
    b.cue(332.26,'New energy and empty D',lambda:b.hover('.algorithm-progress'),.7)
    b.cue(338.80,'Reset original',reset,.85)
    b.cue(341.9,'Horizontal seam',lambda:(b.click('DP ngang'),b.wait('window.__videoInput.direction==="horizontal"&&window.__videoBatch.dpDone===0'),b.click('Xem một seam'),workflow_done()),1.1)
    assert abs(b.state()['batch']['cost']-859.2115398757535)<1e-8
    b.cue(347.0,'Delete horizontal seam',lambda:(b.click('Xóa một seam'),b.wait('document.querySelector(".canvas-stage canvas").height===4&&window.__videoBatch.dpDone===0')),1.2)
    b.cue(352.72,'Reset and vertical mask mode',lambda:(reset(),b.click('DP dọc'),b.wait('window.__videoInput.direction==="vertical"&&window.__videoBatch.dpDone===0')),1.0)
    b.cue(355.0,'Zoom and one-pixel brush',lambda:(b.click_selector('button[aria-label="Phóng to ảnh hiển thị"]'),b.value('input[aria-label="Cỡ cọ"]',1)),1.0)
    b.cue(357.5,'Protect pixel 2 2',lambda:(b.click('Cọ vẽ'),b.pixel(2,2),mask_ready(1)),.95)
    b.cue(360.0,'Seam avoids protected pixel',lambda:(b.click('Xem một seam'),workflow_done()),1.2)
    assert abs(b.state()['batch']['cost']-1305.1548232175312)<1e-8
    b.cue(367.82,'Erase protected pixel',lambda:(b.click('Tẩy'),b.pixel(2,2),mask_ready(0)),.9)
    b.cue(369.0,'Clear mask',lambda:b.click('Xóa mask'),.7)
    b.cue(370.0,'Protect entire row',lambda:(b.click('Cọ vẽ'),b.paint_row(2),mask_ready(4)),1.0)
    b.cue(372.38,'No feasible seam',lambda:(b.click('Xem một seam'),b.wait('window.__videoBatch.phase==="blocked"')),1.0)
    b.cue(377.32,'Mask committed after stroke',lambda:b.hover('.algorithm-progress'),.7)
    b.cue(385.92,'Upload real test image',to_real,1.4)
    b.cue(392.34,'Real input 640 by 426',lambda:b.hover('.canvas-stage'),.7)
    b.cue(398.68,'First real seam and cost',lambda:(b.click('Xem một seam'),workflow_done()),2.0)
    assert abs(b.state()['batch']['cost']-4643.4131872672415)<1e-8
    b.cue(407.4,'Delete first real seam',lambda:(b.click('Xóa một seam'),b.wait('document.querySelector(".canvas-stage canvas").width===639&&window.__videoBatch.dpDone===0',45)),1.2)
    b.cue(411.70,'Target 512 and pause',target_start,4.7)
    b.cue(416.5,'Resume - all 127 remaining deletions',target_finish,10.4)
    b.cue(431.32,'Completed target and recomputed input',lambda:b.hover('.workflow-status'),.7)
    b.cue(435.84,'History has 127 task iterations',history,1.0)
    b.cue(438.2,'Export final PNG',lambda:(b.click('Tải PNG'),time.sleep(.6)),1.0)
    b.cue(443.9,'Comparison of original and methods',compare,1.2)
    b.cue(447.16,'Scale and center crop',lambda:b.hover('.compare-card:nth-child(3)'),.65)
    b.cue(452.0,'Seam result and changed background',lambda:b.hover('.compare-card:nth-child(2)'),.65)
    b.cue(457.46,'Qualitative single-image observation',lambda:b.hover('.comparison-disclosure'),.65)
    # Capture the separately labeled cancellation example last, then place it at its spoken cue.
    b.cue(427.24,'Separate cancellation example',cancel_branch,3.4)
finally:
    b.stop();print('CAPTURE FINISHED',len(b.frames),'frames',len(b.actions),'cues',flush=True)
