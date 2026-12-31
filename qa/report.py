"""Build the submission-facing catalog and evaluation from recorded results."""
from pathlib import Path
import collections,hashlib,json,zipfile,shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from paths import resolve_file
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'qa/results'
def read(path):return json.loads(resolve_file(path).read_text(encoding='utf-8'))
def write(path,text):
    if path.startswith('docs/testing/'):
        text=text.replace('../qa/', '../../qa/').replace('../testcases/', '../../testcases/').replace('(development_ai_report.md)', '(../development/development_ai_report.md)')
    resolve_file(path).write_text(text+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(resolve_file(path).read_bytes()).hexdigest()
manifest=read('testcases/manifest.json');correct=read('qa/results/correctness.json');bench=read('qa/results/benchmark.json');ui=read('qa/results/ui.json');gates=read('qa/results/gates.json');unit=read('qa/results/unit.json')
# Keep the verified PNG export in a stable, tracked evidence directory. The browser
# download cache remains ignored; relocating bytes does not change the test result.
for check in ui['checks']:
    exported=check.get('observed',{}).get('file')
    if exported:
        source=ROOT/exported
        assert sha(exported)==check['observed']['sha256']
        target=OUT/'exports'/(check['id']+source.suffix)
        target.parent.mkdir(parents=True,exist_ok=True)
        if source.resolve()!=target.resolve():shutil.copy2(source,target)
        check['observed']['file']=target.relative_to(ROOT).as_posix()
(OUT/'ui.json').write_text(json.dumps(ui,ensure_ascii=False,indent=2),encoding='utf-8')
for report in [correct,bench]:
    for path,digest in report['environment']['fingerprint'].items():assert sha(path)==digest,'Stale result: '+path
for path,digest in gates['fingerprint'].items():assert sha(path)==digest,'Stale gate: '+path
for name,digest in ui['environment']['appSourceSha256'].items():assert sha('src/'+name)==digest,'Stale UI source: '+name
assert sha('qa/browser.py')==ui['environment']['harnessSha256'],'Stale UI harness'
for path,digest in ui['environment']['uiInputSha256'].items():assert sha(path)==digest,'Stale UI input: '+path
assert sha('testcases/manifest.json')==ui['environment']['manifestSha256'],'Stale UI manifest'
case_rows=[]
for c in manifest['cases']:
    expected=read(c['files']['expected']['path'])['directions']
    cost=lambda d:'không có seam' if expected[d]['cost'] is None else f"{expected[d]['cost']:.6f}"
    case_rows.append(f"| {c['id']} | {c['kind']} / {c['group']} | {c['width']} × {c['height']} | {c['pattern']} | {c['mask']} | {cost('vertical')} | {cost('horizontal')} |")
catalog='''# Danh mục testcase

ID và định nghĩa máy đọc nằm trong [manifest.json](../testcases/manifest.json). Kết quả mong đợi đầy đủ nằm trong `testcases/expected`; số ở bảng dưới chỉ làm tròn để đọc. Ca DP dùng E quy định trực tiếp; ca IMG/PERF dùng E từ RGB. PNG của ca DP không đại diện cho E quy định.

## 1. Dataset và cost mong đợi

| ID | Loại / nhóm | Kích thước | Pattern | Mask | Cost dọc | Cost ngang |
|---|---|---|---|---|---:|---:|
'''+ '\n'.join(case_rows)+'''

## 2. Ca lõi không hợp lệ

| ID | Thao tác | Nội dung sai | Kỳ vọng |
|---|---|---|---|
'''+ '\n'.join(f"| {c['id']} | {c['operation']} | {c['reason']} | Ném lỗi, không trả ảnh/seam thành công |" for c in manifest['invalid'])+'''

## 3. Ca trình duyệt

Tiền điều kiện chung: Vite và Chrome riêng đang chạy; fixture không bị đổi; profile QA không có công việc của người dùng. Script thực hiện reload/upload để tạo tiền điều kiện từng nhóm. Các hàm trong `qa/browser.py` là các bước tái chạy chi tiết; file kết quả chứa observed, thời lượng và ảnh chụp từng ID.

| ID | Kịch bản | Kết quả mong đợi | Kết quả mới nhất |
|---|---|---|---|
'''+ '\n'.join(f"| {c['id']} | {c['title']} | {c['expected']} | {c['status']} |" for c in ui['checks'])+'''

## 4. Tiêu chí so sánh và phần chưa chạy

Quy tắc dung sai, oracle, bất biến và ma trận yêu cầu ở [test_plan.md](test_plan.md). Kết quả máy đọc ở `qa/results/correctness.json` và `ui.json`. MAN-01…MAN-04 chưa chạy; không cộng vào số PASS. Kiểm thử Chrome ở 390 pixel chỉ kiểm tra responsive, chưa đại diện cho thiết bị cảm ứng.
'''
write('docs/testing/testcase_catalog.md',catalog)
write('testcases/README.md','''# Bộ dữ liệu thử nghiệm bàn giao

Bộ này chứa 26 dataset và các file UI bổ sung. Dữ liệu được tạo bằng `qa/generate.py`, có seed và SHA-256; xem [thiết kế kiểm thử](../docs/testing/test_plan.md), [danh mục testcase](../docs/testing/testcase_catalog.md) và [hướng dẫn chạy](../qa/README.md).

## Định dạng

- `manifest.json`: ID, kích thước, loại dữ liệu, pattern, mask và hash mỗi file. Path trong manifest tính từ thư mục gốc project.
- `data/*.rgba`: 4 byte/pixel theo R,G,B,A; thứ tự hàng, từ trái sang phải và trên xuống dưới.
- `data/*.mask`: 1 byte/pixel, 0 cho phép và 1 bảo vệ, cùng thứ tự RGBA.
- `data/*.energy.json`: E quy định cho nhóm DP; ca này kiểm tra lõi, không dùng E suy từ PNG đi kèm.
- `images/*.png` và JPEG riêng: ảnh có thể đưa vào UI. Chọn IMG/PERF để đối chiếu E từ ảnh thật.
- `masks/*.png`: đen không bảo vệ, trắng bảo vệ; dùng để đối chiếu thủ công. UI không có chức năng upload mask.
- `expected/*.json`: cost và seam từng hướng, loại oracle, hash ảnh/mask sau các lượt xóa. `null` nghĩa không có seam.
- `expected/*.oracle.zlib`: zlib của 20N byte little-endian, với N=W×H: N số Float64 E ảnh gốc, N số Float64 D của hướng đang xét, N số Int32 parent của hướng đó. D/parent hướng ngang dùng tọa độ chuyển vị. Infinity lưu theo IEEE-754; parent chưa có là −1.
- `invalid`: TXT, PNG hỏng và PNG vượt 12 MiB để kiểm tra từ chối đầu vào.

Ca nhỏ dùng vét cạn mọi đường; ca lớn dùng implementation Python riêng của cùng recurrence. Một số ca DP có cost/seam tính tay được kiểm tra trong generator. Runner còn kiểm tra bất biến và 5 quan hệ biến đổi đầu vào.

Ảnh, mask và nhiễu được tạo bằng script, không lấy từ nguồn ảnh bên ngoài. Muốn đổi dữ liệu cần đổi công thức/seed trong generator và sinh lại oracle; không ghi đè expected bằng output của sản phẩm để làm ca kiểm tra qua.
''')
groups=collections.Counter(c['group'] for c in correct['checks'])
env=bench['environment'];chromev=ui['environment']['chrome']['product']
passed=correct['summary']['failed']==0 and ui['summary']['failed']==0 and all(g['status']=='PASS' for g in gates['results']) and unit['numFailedTests']==0
rows=[]
for m in bench['measurements']:
    stats=m['stats'];rows.append(f"| {m['id']} | {'Dọc' if m['direction']=='vertical' else 'Ngang'} | {m['width']} × {m['height']} | {m['pixels']:,} | {stats['energyMs']['median']:.3f} | {stats['fillMs']['median']:.3f} | {stats['traceMs']['median']:.3f} | {stats['removeMs']['median']:.3f} | {stats['totalMs']['median']:.3f} | {stats['totalMs']['p95']:.3f} |")
fig,ax=plt.subplots(figsize=(8,4.7))
for direction,label in [('vertical','Vertical'),('horizontal','Horizontal')]:
    points=[m for m in bench['measurements'] if m['direction']==direction and m['id'].startswith('PERF-')]
    ax.plot([m['pixels'] for m in points],[m['stats']['fillMs']['median'] for m in points],marker='o',label=label)
ax.set_xscale('log',base=2);ax.set_yscale('log',base=2);ax.set_xlabel('Pixels (W x H)');ax.set_ylabel('Median DP fill time (ms)');ax.set_title('Measured DP fill — seeded noise, 7 repetitions');ax.grid(True,which='both',alpha=.25);ax.legend();fig.tight_layout();fig.savefig(OUT/'dp-timing.svg');fig.savefig(OUT/'dp-timing.png',dpi=160);plt.close(fig)
before=read('qa/results/rescale-before.json');after=next(c for c in ui['checks'] if c['id']=='UI-05')
defects={'findings':[
 {'id':'DEF-01','category':'product-UI','severity':'Medium','title':'Thông báo ảnh làm việc bị ẩn trong details đóng','status':'FIXED_VERIFIED' if after['status']=='PASS' and after['observed'].get('noticeVisible') else 'OPEN','before':before,'fix':'Đưa notice ra ngoài input-tools trong App.tsx, thêm role=status','retest':'UI-05','afterScreenshot':after.get('screenshot')},
 {'id':'ENV-01','category':'QA-environment','severity':'Medium','title':'Vite watcher EBUSY khi artifact tải PNG đang bị khóa trên Windows','status':'FIXED_VERIFIED' if all(c['status']=='PASS' for c in ui['checks'] if c['id'] in ['UI-29','UI-30','UI-32']) else 'OPEN','evidence':'qa/results/vite-first-error.log','fix':'Tải tạm ngoài workspace; Vite bỏ qua qa/results và testcases; lưu PNG hoàn tất','retest':['UI-29','UI-30','UI-32']}
]};(OUT/'findings.json').write_text(json.dumps(defects,ensure_ascii=False,indent=2),encoding='utf-8')
evaluation=f'''# Thực nghiệm và kết quả đánh giá

## 1. Phạm vi và mốc kết quả

Kết quả được tổng hợp từ các file máy đọc, không điền số liệu benchmark bằng tay. Mốc correctness/benchmark: **{env['timestamp']}**; mốc UI: **{ui['environment']['timestamp']}** (UTC). Fingerprint source, manifest và input UI đã đối chiếu với bản hiện tại trước khi tạo tài liệu.

Mục tiêu đánh giá: thuật toán tìm seam đúng, trạng thái từng bước trung thực, xóa seam/mask nhất quán và workflow thao tác sử dụng được. Các phép kiểm tra hình ảnh xác nhận pixel/kích thước; chưa chấm chất lượng thẩm mỹ hoặc mức độ bảo toàn ngữ nghĩa vật thể.

## 2. Môi trường

| Thành phần | Giá trị ghi nhận |
|---|---|
| OS | {env['os']} {env['release']} / {env['arch']} |
| CPU | {env['cpu']} |
| CPU logic / RAM hệ thống | {env['logicalCpus']} / {env['totalMemoryBytes']/1024**3:.2f} GiB |
| Node | {env['node']} |
| Python QA | {ui['environment']['python']} |
| Trình duyệt | {chromev} |
| Viewport | 1440 × 1000; 1024 × 1000; 390 × 1000, DPR 1 |

Không đo peak memory của thuật toán hoặc FPS. Các dependency và công thức bộ dữ liệu được lưu trong lockfile, `qa/requirements.txt` và manifest.

## 3. Tổng hợp kết quả

| Nhóm | Qua / tổng | Không qua |
|---|---:|---:|
| Regression Vitest | {unit['numPassedTests']}/{unit['numTotalTests']} | {unit['numFailedTests']} |
| Ca hướng trên 26 dataset | {sum(c['status']=='PASS' for c in correct['checks'] if c['group']=='correctness')}/{groups['correctness']} | {sum(c['status']=='FAIL' for c in correct['checks'] if c['group']=='correctness')} |
| Đầu vào lõi sai | {sum(c['status']=='PASS' for c in correct['checks'] if c['group']=='invalid-core')}/{groups['invalid-core']} | {sum(c['status']=='FAIL' for c in correct['checks'] if c['group']=='invalid-core')} |
| Biến đổi đầu vào | {sum(c['status']=='PASS' for c in correct['checks'] if c['group']=='metamorphic')}/{groups['metamorphic']} | {sum(c['status']=='FAIL' for c in correct['checks'] if c['group']=='metamorphic')} |
| Integrity | {sum(c['status']=='PASS' for c in correct['checks'] if c['group']=='integrity')}/{groups['integrity']} | {sum(c['status']=='FAIL' for c in correct['checks'] if c['group']=='integrity')} |
| Tổng runner dữ liệu | {correct['summary']['passed']}/{correct['summary']['total']} | {correct['summary']['failed']} |
| UI Chrome | {ui['summary']['passed']}/{ui['summary']['total']} | {ui['summary']['failed']} |
| Kiểm tra thủ công MAN-01…MAN-04 | NOT_RUN | Chưa kết luận |

Typecheck: {next(g['status'] for g in gates['results'] if g['id']=='typecheck')}. Production build: {next(g['status'] for g in gates['results'] if g['id']=='build')}. Kết luận đối với **phạm vi tự động đã chạy**: **{'ĐẠT' if passed else 'CHƯA ĐẠT'}**. Không suy ra coverage source 100% hoặc toàn bộ bộ nộp đã hoàn thiện.

Mọi E/D/parent của 52 ca hướng đã được đối chiếu, không chỉ cost cuối. Các ca IMG có tối đa ba lượt xóa được đối chiếu cost/seam và hash RGBA/mask mới. Oracle nhỏ vét cạn; oracle lớn cùng recurrence được cài riêng trong Python, kèm kiểm tra bất biến và biến đổi.

## 4. Thời gian thực hiện

Mỗi cấu hình có 2 warm-up bị loại, 7 mẫu đo tuần tự. Bảng dùng ms và median; p95 dùng nearest-rank nên với 7 mẫu bằng mẫu lớn nhất. Tổng gồm E, chuyển vị, cấp phát, DP, chọn điểm cuối, truy vết và xóa. File CSV còn có mốc chuyển vị/cấp phát/chọn điểm cuối; JSON lưu từng mẫu thô và min/max.

| Dataset | Hướng | Kích thước | Pixel | E | Điền D | Truy vết | Xóa | Tổng median | Tổng p95 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
'''+ '\n'.join(rows)+'''

![Thời gian điền DP đo trên nhiễu xác định](../qa/results/dp-timing.png)

Biểu đồ chỉ dùng nhóm PERF cùng cách tạo nhiễu và không mask. IMG-15 có mask và pattern khác, nên không dùng trực tiếp để kết luận tỷ lệ tăng thời gian theo kích thước của nhóm PERF. Chuyển vị và xóa ngang thêm công việc sao chép ảnh; số đo cụ thể có thể biến thiên bởi JIT/GC và hệ điều hành. Phân tích Θ(WH) của lõi nằm trong `algorithm.md`; một lượt benchmark trên một máy chưa tự chứng minh độ phức tạp.

### Chi phí phiên trực quan chạy nhanh, chưa gồm UI

| Dataset | Kích thước | Số mẫu sau warm-up | Median LearningSession (ms) |
|---|---|---:|---:|
'''+ '\n'.join(f"| {m['id']} | {m['width']} × {m['height']} | {m['repetitions']} | {m['medianMs']:.3f} |" for m in bench['sessionMeasurements'])+'''

Đo phiên gồm tính E, chạy D và tạo dữ liệu snapshot theo 4096 pixel/nhịp. Không gồm truyền Worker, lịch 32/220 ms, React/Canvas, thời gian đọc của người dùng hoặc FPS. Do đó thời gian trình diễn trên UI sẽ khác thời gian lõi.

## 5. Trực quan và UX

- UI-07 xác nhận RGB opaque upload trùng fixture, E có đủ trong khi D = 0 và mã chưa sáng.
- UI-09…UI-14 kiểm tra thời điểm ghi D/parent, tiền nhiệm, điểm quan sát, tạm dừng mã, đổi chế độ và tọa độ ngang.
- UI-16…UI-19 kiểm tra cọ 1 pixel khi zoom, tẩy, clear mask và một lần tạo Worker sau nét kéo. Đo mutation DOM không đại diện toàn bộ số render React.
- UI-22…UI-24 kiểm tra cả byte RGB sau xóa ở hai hướng; UI-26…UI-28 kiểm tra pause/resume/cancel/reset và reply lỗi thời.
- UI-29 kiểm tra PNG tải thật, signature, kích thước và hash. UI-30 kiểm tra canvas so sánh cùng kích thước đích.
- UI-31 kiểm tra tràn ngang. UI-32 lấy mẫu chiều cao mỗi 20 ms ở desktop/mobile; các số đo nằm trong `ui.json`. Đây là đo một lượt workflow, không phải đánh giá UX của người dùng.

## 6. Lỗi phát hiện và kiểm tra lại

| ID | Phân loại | Hiện tượng | Xử lý | Trạng thái |
|---|---|---|---|---|
| DEF-01 | UI, Medium | Notice giảm ảnh nằm trong details đóng; checkVisibility=false | Đưa notice ra ngoài details; UI-05 kiểm tra cả nội dung và khả năng hiển thị | FIXED_VERIFIED |
| ENV-01 | Môi trường QA, Medium | Vite dừng do EBUSY khi watch PNG đang tải/chép trên Windows | Tải tạm ngoài workspace và bỏ qua thư mục artifact trong watcher | FIXED_VERIFIED |

`rescale-before.json` và ảnh DEF-01-before lưu bằng chứng trước sửa. `ui-first-attempt.json` ghi một lượt có 30/33 qua, ba ca sau xuất PNG bị server dừng; các FAIL đó là gián đoạn môi trường. `vite-first-error.log` lưu lỗi watcher; kết quả chốt lấy từ lượt chạy lại `ui.json`.

Script QA cũng được chỉnh khi phát hiện selector sai dấu nháy, Infinity bị chuyển thành null khi qua JSON, và phép kiểm tra text trong details đóng chưa kiểm tra khả năng nhìn thấy. Các lỗi script không được tính thành lỗi thuật toán; tiêu chí được sửa để phản ánh hành vi cần xác minh rồi chạy lại.

## 7. Hạn chế và phần chưa kết luận

- Chỉ đo trên một máy và một Chrome headless. Các ca cảm ứng thật, Firefox/Safari, đánh giá mức dễ hiểu và ảnh thực tế ở MAN-01…MAN-04 chưa chạy.
- Chưa có kiểm thử accessibility đầy đủ, FPS, peak memory, file màu/EXIF đa dạng hoặc stress hàng trăm seam.
- Dữ liệu chủ yếu tổng hợp, từ 1 × 1 đến 640 × 640. Kiểm tra ảnh upload 800 × 600 xác nhận giới hạn working image, không benchmark DP trên ảnh 800 × 600 ở UI.
- Chưa đo code coverage. Truy vết yêu cầu không đồng nghĩa bao phủ mọi nhánh hoặc mọi dữ liệu.
- UI nhanh hiển thị bước cuối mỗi nhịp; chế độ từng dòng mới quan sát từng checkpoint DP. E được chuẩn bị trước DP.
- Tối ưu cost seam hiện tại không bảo đảm chuỗi xóa tối ưu toàn cục hoặc bảo toàn ý nghĩa vật thể.

## 8. Bằng chứng và cách tái chạy

Xem [thiết kế](test_plan.md), [danh mục](testcase_catalog.md), [hướng dẫn QA](../qa/README.md), `qa/results/correctness.json`, `benchmark.json`, `benchmark.csv`, `instruction-trace.json`, `ui.json`, `gates.json`, `unit.json`, `findings.json` và ảnh chụp từng ID. Bundle ZIP gồm dataset, script và kết quả; cần source của ứng dụng để tái chạy runner.

**Công bố công cụ:** Bộ sinh dữ liệu, script QA và tài liệu đánh giá được trợ lý Codex hỗ trợ xây dựng và thực hiện trong workspace theo yêu cầu của sinh viên. Kết quả trên là dữ liệu chạy thực tế, chưa phải hoạt động kiểm thử độc lập do sinh viên tự thực hiện hoặc một đội QA bên ngoài chứng nhận.
'''
write('docs/testing/evaluation.md',evaluation)
write('docs/testing/verification.md',f'''# Xác minh bản có bộ QA chuẩn hóa

Mốc kết quả: {env['timestamp']} (UTC).

- Typecheck và production build: xem `qa/results/gates.json` cùng log.
- Vitest: {unit['numPassedTests']}/{unit['numTotalTests']} ca qua.
- Runner dữ liệu: {correct['summary']['passed']}/{correct['summary']['total']} mục qua; gồm integrity, ca hướng, ca sai và biến đổi.
- UI Chrome: {ui['summary']['passed']}/{ui['summary']['total']} ca qua.
- 12 cấu hình benchmark lõi, 3 cấu hình LearningSession; lưu toàn bộ mẫu thô.
- DEF-01 và ENV-01 có bằng chứng trước sửa và ca kiểm tra lại.

Chi tiết hiện tại nằm trong [evaluation.md](evaluation.md), [test_plan.md](test_plan.md), [testcase_catalog.md](testcase_catalog.md) và [qa/README.md](../qa/README.md). Các kết quả 37 ca/UX của phiên trước vẫn được tường thuật trong `development_ai_report.md`; đánh giá này là mốc kiểm tra mới.

MAN-01…MAN-04 chưa chạy. Chưa đo FPS, peak memory, cảm ứng thật hoặc các trình duyệt khác; không coi kết quả tự động là xác nhận toàn bộ bộ nộp hoàn thiện.
''')
import sys
bundle=OUT/'testcase_experiment_bundle.zip'
if '--bundle' in sys.argv:
    files=[]
    for folder in [resolve_file('testcases/manifest.json').parent,ROOT/'qa']:
        for p in folder.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p!=bundle and 'downloads' not in p.parts and p.name not in ['vite.pid','inspect_rescale.py']:
                files.append(p)
    files.extend(ROOT/'docs/testing'/name for name in ['test_plan.md','testcase_catalog.md','evaluation.md','verification.md'])
    for result in ui['checks']:
        exported=result.get('observed',{}).get('file')
        if exported and (ROOT/exported).is_file():files.append(ROOT/exported)
    with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(set(files)):
            name=p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else 'testcases/'+p.relative_to(resolve_file('testcases/manifest.json').parent).as_posix()
            z.write(p,name)
print(json.dumps({'status':'PASS' if passed else 'FAIL','source_and_fixture_fingerprints':'MATCH','catalogDatasets':len(manifest['cases']),'bundleBytes':bundle.stat().st_size if '--bundle' in sys.argv else None,'documents':['docs/testing/test_plan.md','docs/testing/testcase_catalog.md','docs/testing/evaluation.md']},ensure_ascii=False))
raise SystemExit(0 if passed else 1)
