"""Repeatable Chrome CDP acceptance tests; never changes application source."""
from pathlib import Path
import argparse,base64,hashlib,json,platform,struct,time,urllib.request,websocket,tempfile,shutil
from reference import energy,solve
from paths import resolve_file
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'qa'/'results';SHOTS=OUT/'screenshots';DOWNLOADS=Path(tempfile.mkdtemp(prefix='seam-qa-downloads-'));SAVEDDOWNLOADS=OUT/'downloads'/str(time.time_ns())
for folder in [OUT,SHOTS,SAVEDDOWNLOADS]:folder.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=9238);parser.add_argument('--url',default='http://127.0.0.1:5173/');args=parser.parse_args()
pages=json.load(urllib.request.urlopen(f'http://127.0.0.1:{args.port}/json'))
page=next((p for p in pages if p['type']=='page' and p['url'].startswith(args.url)),None)
if not page:raise RuntimeError('Open the application URL in the debug Chrome instance first.')
ws=websocket.create_connection(page['webSocketDebuggerUrl'],suppress_origin=True,timeout=30);serial=0;exceptions=[];results=[];automation_exception_ids=set()
def call(method,params=None):
    global serial
    serial+=1;sid=serial;ws.send(json.dumps({'id':sid,'method':method,'params':params or {}}))
    while True:
        msg=json.loads(ws.recv())
        if msg.get('method')=='Runtime.exceptionThrown' and msg['params']['exceptionDetails']['exceptionId'] not in automation_exception_ids:exceptions.append(msg['params'])
        if msg.get('id')==sid:
            if 'error' in msg:raise RuntimeError(str(msg['error']))
            return msg.get('result',{})
def js(expression):
    r=call('Runtime.evaluate',{'expression':expression,'returnByValue':True,'awaitPromise':True})
    if 'exceptionDetails' in r:
        eid=r['exceptionDetails']['exceptionId'];automation_exception_ids.add(eid)
        exceptions[:]=[e for e in exceptions if e['exceptionDetails']['exceptionId']!=eid]
        raise RuntimeError(str(r['exceptionDetails']))
    return r['result'].get('value')
def wait(expression,timeout=15):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if js(expression):return
        time.sleep(.06)
    raise RuntimeError('Timeout: '+expression)
def button(label):
    assert js('(()=>{const b=[...document.querySelectorAll("button")].find(b=>b.textContent==='+json.dumps(label)+');if(!b||b.disabled)return false;b.click();return true})()'),f'Button unavailable: {label}'
def set_input(selector,value):
    js('(()=>{const e=document.querySelector('+json.dumps(selector)+');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set.call(e,'+json.dumps(str(value))+');e.dispatchEvent(new Event("input",{bubbles:true}));e.dispatchEvent(new Event("change",{bubbles:true}))})()');time.sleep(.08)
def select(value):
    js('(()=>{const e=document.querySelector(".lesson-controls select");e.value='+json.dumps(str(value))+';e.dispatchEvent(new Event("change",{bubbles:true}))})()');time.sleep(.08)
def metrics(width):
    call('Emulation.setDeviceMetricsOverride',{'width':width,'height':1000,'deviceScaleFactor':1,'mobile':False});call('Emulation.setPageScaleFactor',{'pageScaleFactor':1});time.sleep(.1)
def raw_upload(path):
    node=call('DOM.getDocument')['root']['nodeId'];node=call('DOM.querySelector',{'nodeId':node,'selector':'input[type=file]'})['nodeId'];call('DOM.setFileInputFiles',{'nodeId':node,'files':[str(resolve_file(path))]})
def ready():wait('[...document.querySelectorAll("button")].some(b=>b.textContent==="Xem một seam"&&!b.disabled)')
def upload(cid):
    raw_upload(f'testcases/images/{cid}.png');time.sleep(.3);ready()
    expected=next(c for c in manifest['cases'] if c['id']==cid)
    wait(f'window.__qaLastInput?.width==={expected["width"]}&&window.__qaLastInput?.height==={expected["height"]}')
def fresh(cid=None,width=1440):
    metrics(width);call('Page.reload');time.sleep(.35);wait('!!document.querySelector("input[type=file]")');
    if cid:upload(cid)
def snapshot():
    return js('(()=>({progress:document.querySelector(".algorithm-progress").innerText,source:document.querySelector(".source-code .lit")?.textContent??null,decision:document.querySelector(".dp-decision")?.innerText??null,stored:document.querySelector(".decision-stored")?.innerText??null,workflow:document.querySelector(".workflow-status").innerText,result:document.querySelector(".dp-result")?.innerText??null,mode:document.querySelector(".lesson-controls select").value,width:document.querySelector(".canvas-stage canvas")?.width,height:document.querySelector(".canvas-stage canvas")?.height,error:document.querySelector(".error")?.innerText??null,last:window.__qaLastBatch,starts:window.__qaStarts}))()')
def step():
    previous=js('window.__qaReplies');button('Bước tiếp');wait('window.__qaReplies>'+str(previous));return snapshot()
def to_source(text,limit=60):
    for _ in range(limit):
        state=step()
        if text in (state['source'] or ''):return state
    raise AssertionError('Source checkpoint missing: '+text)
def point(x,y):
    js('document.querySelector(".canvas-stage canvas").scrollIntoView({block:"center",behavior:"instant"})');time.sleep(.08)
    r=js('(()=>{const c=document.querySelector(".canvas-stage canvas"),r=c.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,iw:c.width,ih:c.height}})()')
    return {'x':r['x']+(x+.5)*r['w']/r['iw'],'y':r['y']+(y+.5)*r['h']/r['ih']}
def stroke(x,y,moves=0):
    p=point(x,y);call('Input.dispatchMouseEvent',{'type':'mousePressed',**p,'button':'left','buttons':1,'clickCount':1})
    for i in range(moves):call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':p['x']+i,'y':p['y'],'button':'left','buttons':1})
    call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':p['x']+max(0,moves-1),'y':p['y'],'button':'left','buttons':0,'clickCount':1});time.sleep(.25);ready()
def focus(x,y):button('Xem pixel');stroke(x,y)
def seek(x,y,done):focus(x,y);button('Xem DP chọn đường trên ảnh');wait(f'window.__qaLastBatch?.dpDone==={done}');time.sleep(.15)
def complete():wait('document.querySelector(".workflow-status").innerText.includes("Hoàn tất")',30);ready()
def screenshot(cid):
    time.sleep(.15);path=SHOTS/f'{cid}.png';path.write_bytes(base64.b64decode(call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})['data']));return path.relative_to(ROOT).as_posix()
def case(cid,title,expected,run):
    started=time.monotonic()
    try:
        details=run() or {};result={'id':cid,'title':title,'expected':expected,'status':'PASS','observed':details}
    except Exception as exc:
        try:observed=snapshot()
        except Exception:observed={'pageUrl':js('location.href')}
        result={'id':cid,'title':title,'expected':expected,'status':'FAIL','error':str(exc),'failureType':'assertion' if isinstance(exc,AssertionError) else 'automation-or-environment','observed':observed}
    result['durationSeconds']=time.monotonic()-started
    try:result['screenshot']=screenshot(cid)
    except Exception as exc:result['screenshotError']=str(exc)
    results.append(result);(OUT/'ui-progress.json').write_text(json.dumps({'checks':results},ensure_ascii=False,indent=2),encoding='utf-8');print(cid,result['status'],result.get('error',''),flush=True)
def check(value,message):assert value,message
def ui_hash():return hashlib.sha256(bytes(js('Array.from(document.querySelector(".canvas-stage canvas").getContext("2d").getImageData(0,0,document.querySelector(".canvas-stage canvas").width,document.querySelector(".canvas-stage canvas").height).data)'))).hexdigest()
manifest=json.loads(resolve_file('testcases/manifest.json').read_text(encoding='utf-8'))
ui_inputs={c['files']['image']['path']:hashlib.sha256(resolve_file(c['files']['image']['path']).read_bytes()).hexdigest() for c in manifest['cases'] if c['id'] in ['IMG-04','IMG-05','IMG-11','IMG-16']}
ui_inputs.update({f['path']:hashlib.sha256(resolve_file(f['path']).read_bytes()).hexdigest() for f in manifest['uiFiles'].values()})
oracle=lambda cid,direction:json.loads(resolve_file(f'testcases/expected/{cid}.json').read_text(encoding='utf-8'))['directions'][direction]
call('Runtime.enable');call('Page.enable');call('Browser.setDownloadBehavior',{'behavior':'allow','downloadPath':str(DOWNLOADS)})
call('Page.addScriptToEvaluateOnNewDocument',{'source':'''window.__qaStarts=0;window.__qaReplies=0;window.__qaLastInput=null;window.__qaLastBatch=null;
const post=Worker.prototype.postMessage;Worker.prototype.postMessage=function(m,...rest){if(m.action==='start'){window.__qaStarts++;window.__qaLastInput={width:m.image.width,height:m.image.height,mask:Array.from(m.image.mask),data:m.image.width*m.image.height<=4096?Array.from(m.image.data):null};this.addEventListener('message',e=>{window.__qaReplies++;const b=e.data.batch;if(b)window.__qaLastBatch={phase:b.phase,cost:b.cost,dpDone:b.dpDone,energyDone:b.energyDone,traceDone:b.traceDone,lastEvent:b.lastEvent};});}return post.call(this,m,...rest);};'''})

def empty():fresh();check(js('[...document.querySelectorAll("button")].filter(b=>["Bước tiếp","Xem một seam","Cọ vẽ"].includes(b.textContent)).every(b=>b.disabled)'),'empty controls enabled');return snapshot()
case('UI-01','Trạng thái chưa có ảnh','Các tác vụ ảnh/DP bị vô hiệu hóa',empty)
def invalid_file(name,expected):
    fresh();raw_upload('testcases/invalid/'+name);wait('!!document.querySelector(".error")');state=snapshot();check(expected in state['error'],'wrong validation message');check(state.get('width') is None,'invalid file creates image');return state
case('UI-02','File không hỗ trợ','Thông báo chỉ PNG/JPEG',lambda:invalid_file('unsupported.txt','PNG'))
case('UI-03','PNG hỏng','Báo lỗi, không tạo ảnh',lambda:invalid_file('corrupt.png',''))
case('UI-04','File vượt 12 MB','Thông báo giới hạn dung lượng',lambda:invalid_file('oversize.png','12 MB'))
def rescale():
    fresh();raw_upload('testcases/images/UI-RESCALE.png');time.sleep(.4);ready();s=snapshot();check((s['width'],s['height'])==(640,480),'wrong scale');notice=js('document.querySelector(".notice").textContent');s['notice']=notice;s['noticeVisible']=js('document.querySelector(".notice").checkVisibility({contentVisibilityAuto:true,visibilityProperty:true})');check('640 × 480' in notice and s['noticeVisible'],'notice not visible: '+repr(notice));return s
case('UI-05','Giới hạn ảnh làm việc','800 × 600 được đổi thành 640 × 480 và có thông báo',rescale)
def jpeg_case():
    fresh();raw_upload('testcases/images/UI-JPEG.jpg');time.sleep(.35);ready();image=js('window.__qaLastInput');check((image['width'],image['height'])==(5,4),'JPEG dimensions');expected=solve(5,4,energy(5,4,image['data']),image['mask'],True);button('Xem một seam');complete();s=snapshot();check(abs(s['last']['cost']-expected['cost'])<1e-7,'JPEG DP cost');return {'cost':s['last']['cost'],'oracle':'exhaustive over browser-decoded RGB','width':5,'height':4}
case('UI-06','JPEG và DP trên dữ liệu đã decode','Ảnh mở được, cost khớp vét cạn trên RGB của ảnh làm việc',jpeg_case)
def real_input():
    fresh('IMG-04');s=snapshot();check(s['source'] is None and s['last']['dpDone']==0,'DP precomputed');check(s['last']['energyDone']==9,'E not ready');check(bytes(js('window.__qaLastInput.data'))==resolve_file('testcases/data/IMG-04.rgba').read_bytes(),'RGB input mismatch');return s
case('UI-07','Ảnh thật và khởi tạo phiên','RGB khớp input; E = 9/9, D = 0/9, chưa sáng mã',real_input)
def energy_toggle():
    before=ui_hash();js('[...document.querySelectorAll(".view-controls label")].find(e=>e.textContent==="Energy").querySelector("input").click()');time.sleep(.1);after=ui_hash();check(before!=after,'energy unchanged');js('[...document.querySelectorAll(".view-controls label")].find(e=>e.textContent==="Energy").querySelector("input").click()');return {'beforeSha256':before,'energySha256':after}
case('UI-08','Energy trước khi có seam','Bản đồ Energy thay canvas khi E sẵn sàng',energy_toggle)
def commit_order():
    fresh('IMG-04');select(0);s=to_source('this.dist[i] = this.energy[i] + best;');check(s['last']['lastEvent']['decision']['distanceWritten'],'D not written');check(not s['last']['lastEvent']['decision']['parentWritten'],'parent written early');check('Chưa ghi' in s['stored'],'missing uncommitted parent');after=step();check('this.parent[i] = chosen;' in after['source'],'next line not parent');check('biên bắt đầu' in after['stored'],'boundary parent');return {'distanceCheckpoint':s,'parentCheckpoint':after}
case('UI-09','Thời điểm ghi D và parent','D ghi trước; parent chỉ hiện ở dòng ghi parent',commit_order)
def seek_case():
    fresh('IMG-04');seek(1,1,4);s=step();check('const i = this.cursor++,' in s['source'] and 'Pixel (1, 1)' in s['decision'],'seek passed target');check(s['last']['lastEvent']['decision']['distance'] is None,'D shown early');return s
case('UI-10','Dừng trước pixel quan sát','4 pixel xong, bước tiếp bắt đầu (1,1)',seek_case)
def predecessors():
    seen=[]
    for _ in range(60):
        s=step();e=s['last']['lastEvent'];source=e['execution']['source'];d=e.get('decision')
        if source.startswith('const value ='):check('Đang xét' in s['decision'],'read label missing');seen.append('read')
        if source=='if (value < best) {':check(js('window.__qaLastBatch.lastEvent.decision.comparison===(window.__qaLastBatch.lastEvent.execution.locals.value<window.__qaLastBatch.lastEvent.execution.locals.best)'),'comparison mismatch');seen.append('compare')
        if source=='this.parent[i] = chosen;':check(d['parentWritten'] and d['parent']==d['chosen'],'parent mismatch');seen.append('parent');break
    check(set(seen)=={'read','compare','parent'},'missing predecessor stages');return {'stages':seen,'state':s}
case('UI-11','Quyết định theo tiền nhiệm','Đọc/so sánh/chọn/lưu khớp trạng thái Worker',predecessors)
def pause_line():
    button('Làm lại');time.sleep(.3);ready();select(0);button('Chạy lượt này');time.sleep(.7);button('Tạm dừng lượt này');time.sleep(.1);before=snapshot()['source'];time.sleep(.45);check(snapshot()['source']==before,'source changes while paused');button('Chạy lượt này');wait('(document.querySelector(".source-code .lit")?.textContent??null)!=='+json.dumps(before));button('Tạm dừng lượt này');return snapshot()
case('UI-12','Tạm dừng và tiếp tục từng dòng','Dòng sáng giữ nguyên khi dừng và đổi khi tiếp tục',pause_line)
def mode_switch():
    select(4096);button('Chạy lượt này');wait('window.__qaLastBatch?.phase==="done"');s=snapshot();check(s['last']['traceDone']==3,'trace duplicated');check(abs(s['last']['cost']-oracle('IMG-04','vertical')['cost'])<1e-7,'mode switch cost');return s
case('UI-13','Chuyển nhanh giữa bước đang dở','Cost đúng, truy vết đúng 3 pixel',mode_switch)
def horizontal():
    fresh('IMG-04');button('DP ngang');time.sleep(.3);ready();seek(1,2,5);s=step();check('Pixel (1, 2)' in s['decision'],'wrong physical point');check('D(0,1)' in s['decision'] and 'D(0,2)' in s['decision'],'wrong predecessors');return s
case('UI-14','DP ngang và tọa độ','Pixel (1,2) tham chiếu cột 0, không dùng tọa độ chuyển vị trên ảnh',horizontal)
def stale_image():
    select(0);button('Chạy lượt này');time.sleep(.3);upload('IMG-05');time.sleep(.5);s=snapshot();check((s['width'],s['height'])==(4,5) and s['last']['dpDone']==0,'old reply overwrites new image');check(s['last']['energyDone']==20,'new E count');return s
case('UI-15','Đổi ảnh trong khi chạy','Phiên mới 4 × 5 có D = 0, kết quả cũ không ghi đè',stale_image)
def zoom_mask():
    fresh('IMG-11');button('Cọ vẽ');set_input('.brush-size input',1);js('[...document.querySelectorAll("button")].find(b=>b.getAttribute("aria-label")==="Phóng to ảnh hiển thị").click()');starts=js('window.__qaStarts');stroke(3,3);wait('window.__qaStarts>'+str(starts));mask=js('window.__qaLastInput.mask');check(sum(mask)==1 and mask[3*16+3]==1,'wrong mask pixel at zoom');return {'protectedPixels':sum(mask),'protectedIndex':mask.index(1),'zoom':js('document.querySelector(".zoom-reset").innerText')}
case('UI-16','Cọ 1 pixel khi zoom','Bảo vệ đúng duy nhất pixel (3,3)',zoom_mask)
def erase():button('Tẩy');starts=js('window.__qaStarts');stroke(3,3);wait('window.__qaStarts>'+str(starts));check(sum(js('window.__qaLastInput.mask'))==0,'erase mismatch');return snapshot()
case('UI-17','Tẩy theo tọa độ zoom','Pixel đã bảo vệ được bỏ khỏi mask',erase)
def clear_mask():
    button('Cọ vẽ');stroke(3,3);button('Xóa mask');time.sleep(.3);ready();check(sum(js('window.__qaLastInput.mask'))==0,'clear mask mismatch');check(snapshot()['last']['dpDone']==0,'DP not invalidated');return snapshot()
case('UI-18','Xóa mask và vô hiệu hóa DP','Mask rỗng và D được khởi tạo lại',clear_mask)
def brush_mutation():
    fresh('IMG-16');button('Cọ vẽ');js('window.__qaMutations=0;window.__qaObserver=new MutationObserver(m=>window.__qaMutations+=m.length);window.__qaObserver.observe(document.querySelector("#algorithm"),{childList:true,subtree:true,attributes:true,characterData:true})');p=point(200,200);starts=js('window.__qaStarts');call('Input.dispatchMouseEvent',{'type':'mousePressed',**p,'button':'left','buttons':1,'clickCount':1})
    for i in range(40):call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':p['x']+i,'y':p['y'],'button':'left','buttons':1})
    mutations=js('window.__qaMutations');during=js('window.__qaStarts');check(mutations==0 and during==starts,'DP update while drawing');call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':p['x']+39,'y':p['y'],'button':'left','buttons':0,'clickCount':1});time.sleep(.4);ready();after=js('window.__qaStarts');check(after==starts+1,'stroke not one worker restart');js('window.__qaObserver.disconnect()');return {'moveEvents':40,'domMutationsDuringStroke':mutations,'workerStartsDuringStroke':during-starts,'workerStartsAfterRelease':after-starts}
case('UI-19','UX nét cọ liên tục','40 move không cập nhật DOM DP; commit khởi tạo đúng một Worker',brush_mutation)
def blocked():
    fresh('IMG-04');button('Cọ vẽ');set_input('.brush-size input',80);stroke(1,1);check(sum(js('window.__qaLastInput.mask'))==9,'mask not full');button('Xem một seam');wait('document.querySelector(".workflow-status").innerText.includes("Mask chặn mọi seam")');s=snapshot();check(s['last']['cost'] is None and 'Chưa có seam hoàn tất' in s['result'],'invalid success result');return s
case('UI-20','Mask chặn toàn bộ','Không có seam, cost null, thông báo bị chặn',blocked)
def preview():
    fresh('IMG-11');button('Xem một seam');complete();s=snapshot();check((s['width'],s['height'])==(16,12),'preview resizes');check(s['mode']=='4096','external mode too slow');check(abs(s['last']['cost']-oracle('IMG-11','vertical')['cost'])<1e-7,'preview cost');return s
case('UI-21','Xem seam thật','Kích thước giữ nguyên, cost khớp oracle',preview)
def one_remove():
    button('Xóa một seam');complete();s=snapshot();r=oracle('IMG-11','vertical')['rounds'][0];check((s['width'],s['height'])==(15,12),'one removal dimensions');check(ui_hash()==r['rgbaSha256'],'one removal RGB mismatch');check(s['last']['dpDone']==0,'next DP not reset');return s
case('UI-22','Xóa một seam dọc','15 × 12, RGB đúng, phiên mới có D = 0',one_remove)
def repeat_vertical():
    set_input('.target-label input',13);button('Thu nhỏ đến đích');complete();s=snapshot();r=oracle('IMG-11','vertical')['rounds'][2];check((s['width'],s['height'])==(13,12),'target dimensions');check('2/2 seam' in s['workflow'],'round count');check(ui_hash()==r['rgbaSha256'],'repeat RGB mismatch');check(js('document.querySelectorAll(".removal-history tbody tr").length')==2,'history rows');return s
case('UI-23','Thu nhỏ liên tiếp và lịch sử','Hai lượt tiếp đạt 13 × 12, RGB khớp và lịch sử 2 hàng',repeat_vertical)
def repeat_horizontal():
    button('Reset ảnh gốc');time.sleep(.3);ready();button('DP ngang');time.sleep(.3);ready();set_input('.target-label input',9);button('Thu nhỏ đến đích');complete();s=snapshot();check((s['width'],s['height'])==(16,9),'horizontal target');check(ui_hash()==oracle('IMG-11','horizontal')['rounds'][2]['rgbaSha256'],'horizontal RGB');return s
case('UI-24','Xóa nhiều seam ngang','16 × 9, RGB sau ba lượt khớp oracle',repeat_horizontal)
def invalid_target():
    for value in [0,2.5,9,10]:
        set_input('.target-label input',value);button('Thu nhỏ đến đích');wait('!!document.querySelector(".error")');check('số nguyên' in snapshot()['error'],'invalid target accepted')
    state=snapshot();check((state['width'],state['height'])==(16,9),'invalid target changes image');return {**state,'rejectedValues':[0,2.5,9,10]}
case('UI-25','Kích thước đích không hợp lệ','Từ chối 0, số thập phân, bằng/lớn hơn chiều hiện tại',invalid_target)
def pause_flow():
    fresh('IMG-16');set_input('.target-label input',638);button('Thu nhỏ đến đích');wait('window.__qaLastBatch?.dpDone>0');button('Tạm dừng');time.sleep(.3);before=snapshot();time.sleep(.4);after=snapshot();check(before['last']['dpDone']==after['last']['dpDone'] and before['width']==after['width'],'workflow not paused');button('Tiếp tục');complete();s=snapshot();check(s['width']==638,'resume target');return {'paused':before,'complete':s}
case('UI-26','Tạm dừng toàn workflow','Dừng ổn định sau reply đang chờ; tiếp tục đạt đích',pause_flow)
def cancel():
    set_input('.target-label input',630);button('Thu nhỏ đến đích');wait('window.__qaLastBatch?.dpDone>0');button('Hủy');time.sleep(.35);ready();before=snapshot();time.sleep(.6);after=snapshot();check(before['width']==after['width'] and after['width']==638,'cancel still removes');check(after['last']['dpDone']==0,'old DP after cancel');return after
case('UI-27','Hủy và reply lỗi thời','Giữ ảnh hiện tại 638 × 640, không xóa tiếp',cancel)
def reset():button('Reset ảnh gốc');time.sleep(.35);ready();s=snapshot();check((s['width'],s['height'])==(640,640),'reset image');check(js('document.querySelectorAll(".removal-history tbody tr").length')==0,'history not cleared');check(s['last']['dpDone']==0 and sum(js('window.__qaLastInput.mask'))==0,'reset state');return s
case('UI-28','Reset toàn bộ','Khôi phục ảnh gốc, mask và lịch sử rỗng, D = 0',reset)
def export_png():
    before=set(DOWNLOADS.iterdir());button('Tải PNG');end=time.monotonic()+10;new=[]
    while time.monotonic()<end:
        new=[p for p in DOWNLOADS.iterdir() if p not in before and p.suffix=='.png']
        if new:break
        time.sleep(.1)
    check(bool(new),'download missing');raw=new[-1].read_bytes();check(raw[:8]==b'\x89PNG\r\n\x1a\n','PNG signature');size=struct.unpack('>II',raw[16:24]);check(size==(640,640),'export dimensions');saved=SAVEDDOWNLOADS/new[-1].name;shutil.copy2(new[-1],saved);return {'file':saved.relative_to(ROOT).as_posix(),'width':size[0],'height':size[1],'sha256':hashlib.sha256(raw).hexdigest()}
case('UI-29','Xuất PNG','Tệp PNG thật, kích thước bằng ảnh hiện tại',export_png)
def comparison():
    fresh('IMG-11');set_input('.target-label input',14);button('Thu nhỏ đến đích');complete();js('document.querySelector(".comparison-disclosure").open=true');sizes=js('[...document.querySelectorAll(".compare-card canvas")].map(c=>[c.width,c.height])');check(sizes==[[16,12],[14,12],[14,12],[14,12]],'comparison dimensions');return {'sizes':sizes}
case('UI-30','Bảng so sánh','Ảnh gốc đúng size, ba phương pháp cùng kích thước đích',comparison)
def responsive():
    sizes=[]
    for width in [1440,1024,390]:metrics(width);check(js('document.documentElement.scrollWidth<=innerWidth'),'horizontal overflow');sizes.append({'width':width,'scrollWidth':js('document.documentElement.scrollWidth')})
    js('document.querySelector("#algorithm").scrollIntoView({block:"start",behavior:"instant"})');return {'viewports':sizes}
case('UI-31','Responsive','Không tràn ngang ở 1440, 1024, 390 pixel',responsive)
def stable():
    observations=[]
    for width in [1440,390]:
        fresh('IMG-11',width);js('window.__qaHeights=[];window.__qaTimer=setInterval(()=>window.__qaHeights.push(["#algorithm",".source-code",".dp-step-details"].map(s=>document.querySelector(s).getBoundingClientRect().height)),20)');button('Xem một seam');complete();js('clearInterval(window.__qaTimer)');spans=js('[0,1,2].map(i=>Math.max(...window.__qaHeights.map(h=>h[i]))-Math.min(...window.__qaHeights.map(h=>h[i])))');check(max(spans)<=1,'unstable height');observations.append({'width':width,'heightSpansPx':spans,'samples':js('window.__qaHeights.length')})
    js('document.querySelector(".learning-layout").scrollIntoView({block:"start",behavior:"instant"})');return {'intervalMs':20,'observations':observations}
case('UI-32','Độ ổn định khung DP','Dao động chiều cao không quá 1 pixel suốt lượt chạy',stable)
def manual_viewport():
    def origin():return js('['+','.join('Number(document.querySelector('+json.dumps('input[aria-label="'+label+'"]')+').value)' for label in ['Cột bắt đầu','Hàng bắt đầu'])+']')
    fresh('IMG-11');button('Xem một seam');complete()
    set_input('input[aria-label="Cột bắt đầu"]',5);set_input('input[aria-label="Hàng bắt đầu"]',4)
    time.sleep(.2)
    manual=origin()
    check(manual==[5,4],'manual viewport snapped back to last event')
    button('Làm lại');wait('window.__qaLastBatch.dpDone===0');step()
    followed=origin()
    check(followed==[0,0],'new algorithm event no longer follows active pixel')
    return {'manualOrigin':manual,'originAfterNewEvent':followed,'imageSize':[16,12]}
case('UI-34','Dịch cửa sổ khi DP dừng','Giữ vùng (5,4) khi dừng; tiếp tục theo pixel khi có sự kiện mới',manual_viewport)
case('UI-33','Lỗi JavaScript','Không có Runtime.exceptionThrown trong workflow',lambda:(check(not exceptions,'runtime errors'),{'exceptions':exceptions})[1])
metadata=call('Browser.getVersion');report={'environment':{'timestamp':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'python':platform.python_version(),'chrome':metadata,'url':args.url,'port':args.port,'manifestSha256':hashlib.sha256(resolve_file('testcases/manifest.json').read_bytes()).hexdigest(),'uiInputSha256':ui_inputs,'harnessSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'appSourceSha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'src').glob('*') if p.is_file()}},'summary':{'total':len(results),'passed':sum(r['status']=='PASS' for r in results),'failed':sum(r['status']=='FAIL' for r in results)},'checks':results,'runtimeExceptions':exceptions}
(OUT/'ui.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report['summary']),flush=True);ws.close()
raise SystemExit(1 if report['summary']['failed'] else 0)
