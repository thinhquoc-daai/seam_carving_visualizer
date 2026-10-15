"""Build a new submission with an explicit allowlist and verify every payload hash."""
from pathlib import Path
import argparse,hashlib,json,shutil,os,re,zipfile,datetime
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parser=argparse.ArgumentParser();parser.add_argument('--name',default='Bo_nop_2026-10-12');args=parser.parse_args()
assert re.fullmatch(r'[A-Za-z0-9_-]+',args.name)
OUT=ROOT/'submission'/args.name
assert OUT.resolve().is_relative_to((ROOT/'submission').resolve())
if OUT.exists():raise SystemExit('Output exists; choose another --name rather than overwrite an existing package.')
APP=OUT/'Source_code/seam_carving_visualizer'
source_map={}
def copy(source,target):
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    assert sha(source)==sha(target)
    source_map[source.resolve()]=target.resolve()
for name in ['src','public','qa','testcases','docs','tools']:
    for source in (ROOT/name).rglob('*'):
        if not source.is_file():continue
        relative=source.relative_to(ROOT)
        if any(x in relative.parts for x in ['__pycache__','.work','node_modules','build']):continue
        if source.suffix in ['.pyc','.pid','.zip']:continue
        if source.name in ['ui-progress.json','vite.stdout.txt','vite.stderr.txt']:continue
        if name=='docs' and source.suffix in ['.docx','.pdf']:continue
        if name=='qa' and 'downloads' in relative.parts:
            ui=json.loads((ROOT/'qa/results/ui.json').read_text(encoding='utf-8'))
            needed={c.get('observed',{}).get('file') for c in ui['checks']}
            if relative.as_posix() not in needed:continue
        copy(source,APP/relative)
for name in ['README.md','.gitignore','index.html','package.json','package-lock.json','tsconfig.json','vite.config.ts']:
    copy(ROOT/name,APP/name)
for source in (ROOT/'testcases').rglob('*'):
    if source.is_file():copy(source,OUT/'Testcase/testcases'/source.relative_to(ROOT/'testcases'))
# The source copy is needed for the harness's existing root-relative paths.
# Use the app copy as canonical for document links from source docs.
for source in (ROOT/'testcases').rglob('*'):
    if source.is_file():source_map[source.resolve()]=(APP/source.relative_to(ROOT)).resolve()
for name in ['report.docx','report.pdf','report_checks.json']:
    copy(ROOT/'docs/report'/name,OUT/'Report'/name)
full_voice_path=ROOT/'docs/assets/full_voice_demo/validation.json'
full_voice=json.loads(full_voice_path.read_text(encoding='utf-8')) if full_voice_path.exists() else None
if full_voice:
    assert full_voice['videoSha256']==sha(ROOT/'media/video_demo.mp4'),'Video differs from full-voice validation'
    assert full_voice['status']=='PASS','Review full voice before packaging'
    protection=[b for b in full_voice['timeline'] if b['label'].startswith('Protection explanation')]
    start=protection[0]['start'];end=protection[-1]['start']+protection[-1]['duration']
    note=(f"Cập nhật video ngày 14/10/2026: video chính Video_demo/video_demo.mp4 dài {full_voice['durationSeconds']:.2f} giây. "
          f"Toàn bộ {full_voice['speechBlocks']} đoạn dùng cùng một giọng tiếng Việt tổng hợp cục bộ. "
          f"Demo bảo vệ nằm tại giây {start:.2f}–{end:.2f}, có lời đọc đầy đủ; hình là checkpoint thật có chú thích. "
          "Lời thuyết minh không được gửi tới dịch vụ TTS. Word/PDF 47 trang vẫn mô tả video nguồn 496,6 giây trước cập nhật.\n")
    (OUT/'Report/VIDEO_UPDATE.txt').write_text(note,encoding='utf-8')
    (OUT/'Video_demo').mkdir(parents=True,exist_ok=True)
    (OUT/'Video_demo/README.md').write_text(note,encoding='utf-8')
    with (OUT/'Video_demo/README.md').open('a',encoding='utf-8') as readme:
        readme.write('Xem video_demo.mp4 cho toàn bộ demo có lời. demo_bao_ve_pixel.mp4 là bản nháp cũ 72 giây không lời, giữ để chỉnh tiếp.\n')
        if full_voice.get('brushEraserFootage'):
            tools=[b for b in full_voice['timeline'] if b['label'].startswith('Brush and eraser')]
            readme.write(f"Thao tác Cọ vẽ, Tẩy và Xóa mask được quay trực tiếp tại giây {tools[0]['start']:.2f}–{tools[-1]['start']+tools[-1]['duration']:.2f}, cùng giọng thuyết minh cục bộ.\n")
elif (ROOT/'docs/assets/video_demo/validation.json').exists():
    video_info=json.loads((ROOT/'docs/assets/video_demo/validation.json').read_text(encoding='utf-8'))
    if video_info.get('protectionInsert'):
        (OUT/'Report/VIDEO_UPDATE.txt').write_text('Cập nhật video ngày 13/10/2026: video chính Video_demo/video_demo.mp4 dài 568,6 giây, đã ghép demo bảo vệ tại 06:26–07:38. Word/PDF 47 trang vẫn mô tả mốc video 496,6 giây trước khi ghép. Đoạn chèn là checkpoint thật có chú thích và không lời; phần thuyết minh trước/sau giữ đúng thứ tự.\n',encoding='utf-8')
copy(ROOT/'media/video_demo.mp4',OUT/'Video_demo/video_demo.mp4')
if (ROOT/'media/demo_bao_ve_pixel.mp4').exists():
    copy(ROOT/'media/demo_bao_ve_pixel.mp4',OUT/'Video_demo/demo_bao_ve_pixel.mp4')
    if not full_voice:
        (OUT/'Video_demo/README.md').write_text('Video chính video_demo.mp4 đã ghép demo bảo vệ điểm ảnh tại 06:26–07:38. Clip demo_bao_ve_pixel.mp4 giữ riêng để chỉnh tiếp. Đoạn này dùng ảnh chụp checkpoint thật kèm chú thích, không có lời đọc: đối chiếu trước/sau bảo vệ, giữ pixel sau xóa và mask chặn mọi seam.\n',encoding='utf-8')
if full_voice:
    copy(ROOT/'media/voice_demo_full.mp3',OUT/'Video_demo/voice_demo_full.mp3')
    copy(ROOT/'media/thuyet_minh_day_du.md',APP/'media/thuyet_minh_day_du.md')
copy(ROOT/'media/thuyet_minh_bo_sung.md',APP/'media/thuyet_minh_bo_sung.md')
copy(ROOT/'media/README.md',APP/'media/README.md')
all_md=list(OUT.rglob('*.md'))
for p in all_md:
    if p.is_relative_to(APP):original=ROOT/p.relative_to(APP)
    elif p.is_relative_to(OUT/'Testcase/testcases'):original=ROOT/'testcases'/p.relative_to(OUT/'Testcase/testcases')
    else:continue
    def fix(m):
        url=m.group(2)
        if url.startswith(('http:','https:','mailto:','#','data:')):return m.group(0)
        base,sep,anchor=url.partition('#');target=(original.parent/base).resolve()
        destination=source_map.get(target)
        if destination is None:
            if target==ROOT/'media/voice_demo.mp3':return m.group(1)+' (âm thanh nguồn giữ ở workspace)'
            return m.group(0)
        return '['+m.group(1)+']('+os.path.relpath(destination,p.parent).replace('\\','/')+(sep+anchor if sep else '')+')'
    p.write_text(re.sub(r'\[([^\]]+)\]\(([^)]+)\)',fix,p.read_text(encoding='utf-8')),encoding='utf-8')
(OUT/'README.md').write_text('''# Bộ bàn giao để preview

Source_code chứa ứng dụng, QA và dữ liệu để chạy nguyên đường dẫn. Testcase là bản dữ liệu riêng theo yêu cầu đề; các file dữ liệu và manifest có cùng hash. Report chứa Word, PDF và kết quả kiểm tra. Video_demo chứa MP4 hiện hành.

Từ Source_code/seam_carving_visualizer: chạy npm ci, npm run typecheck, npm test, npm run build; npm run dev để mở demo. Hướng dẫn QA nằm trong qa/README.md. Không có node_modules, cache, model hoặc khung hình sản xuất trong bộ này.

Thông tin video hiện hành nằm trong Video_demo/README.md và Report/VIDEO_UPDATE.txt (nếu có). Thông tin cá nhân trên bìa và quyền truy cập nơi nộp cần người thực hiện xác nhận. Đây chưa phải xác nhận đã nộp bài.
''',encoding='utf-8')
(OUT/'Testcase/README.md').write_text('# Bộ testcase\n\nDữ liệu ở testcases/. Chạy QA trong ../Source_code/seam_carving_visualizer theo qa/README.md. Bản sao trong source và bản tại đây dùng cùng dữ liệu; không kèm ZIP tổng hợp trùng lặp.\n',encoding='utf-8')
bad=[]
for p in OUT.rglob('*.md'):
    for url in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if not url.startswith(('http:','https:','mailto:','#','data:')) and not (p.parent/url.split('#')[0]).exists():bad.append((str(p.relative_to(OUT)),url))
assert not bad,bad
for source in (ROOT/'testcases').rglob('*'):
    if source.is_file() and source.name!='README.md':
        assert sha(source)==sha(APP/source.relative_to(ROOT))==sha(OUT/'Testcase/testcases'/source.relative_to(ROOT/'testcases'))
entries=[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.rglob('*')) if p.is_file()]
assert not any(set(e['path'].split('/'))&{'.git','.work','node_modules','chrome-profile','.npm-cache','dist'} for e in entries)
manifest={'createdDate':full_voice['date'] if full_voice else datetime.date.today().isoformat(),'status':'PREVIEW','files':entries,'totalBytes':sum(e['bytes'] for e in entries),'brokenMarkdownLinks':bad,'testcaseCopiesMatch':True}
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
archive=OUT.with_suffix('.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file():z.write(p,p.relative_to(OUT.parent).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for entry in entries:assert hashlib.sha256(z.read(OUT.name+'/'+entry['path'])).hexdigest()==entry['sha256']
print(json.dumps({'directory':str(OUT),'zip':str(archive),'files':len(entries),'uncompressedMiB':round(manifest['totalBytes']/1024**2,2),'zipMiB':round(archive.stat().st_size/1024**2,2),'hashes':'PASS','links':'PASS'},ensure_ascii=False))
