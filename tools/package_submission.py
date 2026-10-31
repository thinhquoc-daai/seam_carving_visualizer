"""Create a four-folder submission using an allowlist; enforce the 400 MB limit."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,zipfile
ROOT=Path(__file__).resolve().parents[1]
LIMIT=400_000_000
LOCAL_ONLY=('tools/video/','docs/build/','docs/assets/full_voice_demo/','docs/assets/markdown_voice_demo/','docs/assets/video_demo/','docs/assets/brush_eraser_demo/','docs/assets/protection_demo/')
ROOT_FILES=('README.md','.gitignore','index.html','package.json','package-lock.json','tsconfig.json','vite.config.ts')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def included(p):
    rel=p.relative_to(ROOT)
    return not rel.as_posix().startswith(LOCAL_ONLY) and not set(rel.parts)&{'__pycache__','node_modules','.work','build'} and p.suffix not in {'.pyc','.pid','.zip','.log'} and p.name not in {'ui-progress.json','vite.stdout.txt','vite.stderr.txt'}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=ROOT.parent/'Seam_Carving_Final_2026-10-16');args=parser.parse_args()
    out=args.output.resolve();archive=out.with_suffix('.zip')
    if out.exists() or archive.exists():raise SystemExit('Output exists; choose a new --output instead of overwriting a delivery.')
    if out==ROOT or ROOT.is_relative_to(out):raise SystemExit('Output must be a separate delivery folder.')
    app=out/'Source_code/seam_carving_visualizer';mapping={}
    def copy(source,target):
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target);assert sha(source)==sha(target);mapping[source.resolve()]=target.resolve()
    report=ROOT/'docs/report';fixtures=ROOT/'testcases';video=ROOT/'media/video_demo.mp4'
    if not (report/'report.docx').exists():report=ROOT.parent.parent/'Report'
    if not (fixtures/'manifest.json').exists():fixtures=ROOT.parent.parent/'Testcase/testcases'
    if not video.exists():video=ROOT.parent.parent/'Video_demo/video_demo.mp4'
    acceptance=json.loads((ROOT/'docs/testing/final_acceptance.json').read_text(encoding='utf-8'))
    assert acceptance['status']=='PASS','Complete clean-source acceptance before creating the final delivery'
    checks=json.loads((report/'report_checks.json').read_text(encoding='utf-8'))
    assert checks['status']=='PASS' and checks['visualReviewComplete'],'Review all report pages before packaging'
    assert sha(report/'report.docx')==checks['sourceSha256'] and sha(report/'report.pdf')==checks['pdfSha256'],'Report changed after verification'
    meta=json.loads((ROOT/'docs/reference/video_demo.json').read_text(encoding='utf-8'))
    assert sha(video)==meta['videoSha256']
    assert meta['fullVideoDecode']==meta['fullAudioDecode']=='PASS'
    ui=json.loads((ROOT/'qa/results/ui.json').read_text(encoding='utf-8'))
    needed={c.get('observed',{}).get('file') for c in ui['checks']}
    for folder in ['src','public','qa','docs','tools']:
        for p in (ROOT/folder).rglob('*'):
            if not p.is_file() or not included(p):continue
            if p.parent in [ROOT/'docs/report',ROOT/'tools/report']:continue
            if 'downloads' in p.relative_to(ROOT).parts and p.relative_to(ROOT).as_posix() not in needed:continue
            copy(p,app/p.relative_to(ROOT))
    for name in ROOT_FILES:copy(ROOT/name,app/name)
    # One canonical fixture copy; qa/paths.py and qa/run.mjs support this layout.
    for p in fixtures.rglob('*'):
        if p.is_file():copy(p,out/'Testcase/testcases'/p.relative_to(fixtures))
    for name in ['report.docx','report.pdf','report.md','report_checks.json','README.md']:copy(report/name,out/'Report'/name)
    copy(video,out/'Video_demo/video_demo.mp4')
    copy(ROOT/'docs/reference/video_demo.json',out/'Video_demo/video_demo.json')
    mapping[(ROOT/'docs/reference/video_demo.json').resolve()]=(app/'docs/reference/video_demo.json').resolve()
    for original,dest in list(mapping.items()):
        if original.suffix!='.md':continue
        def fix(m):
            label,url=m.groups()
            if url.startswith(('http:','https:','mailto:','#','data:')):return m.group(0)
            base,sep,anchor=url.partition('#');target=mapping.get((original.parent/base).resolve())
            if target is None:return m.group(0)
            return '['+label+']('+os.path.relpath(target,dest.parent).replace('\\','/')+(sep+anchor if sep else '')+')'
        dest.write_text(re.sub(r'\[([^\]]+)\]\(([^)]+)\)',fix,original.read_text(encoding='utf-8')),encoding='utf-8')
    (out/'README.md').write_text('''# Bộ bàn giao Seam Carving

Source_code chứa toàn bộ mã ứng dụng, unit test và công cụ kiểm thử. Video_demo chứa video cuối có lời thuyết minh tiếng Việt. Testcase chứa một bản dữ liệu duy nhất cùng expected và manifest. Report chứa Word, PDF và nội dung báo cáo để tìm kiếm.

Tại Source_code/seam_carving_visualizer, chạy `npm ci`, `npm run typecheck`, `npm test`, `npm run build`; chạy `npm run dev` để mở demo. Dùng `npm.cmd` nếu PowerShell chặn npm.ps1. Hướng dẫn QA ở qa/README.md; bộ QA tự tìm dữ liệu ở thư mục Testcase bên cạnh Source_code.

Không cần model giọng đọc, Python hay công cụ dựng video để chạy ứng dụng. Python chỉ cần khi tái chạy QA hoặc kiểm tra tài liệu. Bộ này không chứa node_modules, cache, model, MP3 rời, clip nháp hoặc khung hình sản xuất. Manifest ghi hash từng file; cả thư mục và ZIP được kiểm tra giới hạn 400.000.000 byte.

Có thể nộp trực tiếp ZIP nếu hệ thống cho phép. Nếu nộp bằng link, chia sẻ quyền tải toàn bộ sản phẩm và thử bằng phiên chưa đăng nhập trước hạn nộp.
''',encoding='utf-8')
    (out/'Video_demo/README.md').write_text(f"# Video demo cuối\n\nvideo_demo.mp4 dài {meta['durationSeconds']:.2f} giây, gồm {meta['speechBlocks']} đoạn bằng cùng giọng tiếng Việt tạo cục bộ. Có phần DP, công cụ bảo vệ và công cụ quan sát bổ sung. Mốc chương và SHA-256 nằm trong video_demo.json.\n",encoding='utf-8')
    (out/'Testcase/README.md').write_text('# Bộ testcase\n\nDữ liệu ở testcases/. Có 26 dataset, dữ liệu lỗi và ảnh thử bổ sung; expected, seed và SHA-256 đi kèm. Chạy `npm run qa:run` từ ../Source_code/seam_carving_visualizer; hướng dẫn ở qa/README.md trong thư mục đó. Không cần sao chép dữ liệu vào source.\n',encoding='utf-8')
    bad=[]
    for p in out.rglob('*.md'):
        for url in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if not url.startswith(('http:','https:','mailto:','#','data:')) and not (p.parent/url.split('#')[0]).exists():bad.append((p.relative_to(out).as_posix(),url))
    assert not bad,bad
    entries=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.rglob('*')) if p.is_file()]
    assert not any('/'+bad+'/' in '/'+e['path']+'/' for e in entries for bad in ['.git','.work','node_modules','__pycache__','tools/video'])
    assert not any(e['path'].endswith('.mp3') or e['path'].endswith('demo_bao_ve_pixel.mp4') for e in entries)
    total=sum(e['bytes'] for e in entries);assert total<=LIMIT,('Folder exceeds 400 MB',total)
    manifest={'date':'2026-10-16','status':'COMPLETE','limitBytes':LIMIT,'files':entries,'payloadBytes':total,'totalBytes':0,'brokenMarkdownLinks':bad,'singleFixtureCopy':True}
    for _ in range(4):
        (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        actual=total+(out/'manifest.json').stat().st_size
        if manifest['totalBytes']==actual:break
        manifest['totalBytes']=actual
    assert actual<=LIMIT,('Folder including manifest exceeds 400 MB',actual)
    partial=archive.with_suffix('.partial.zip')
    with zipfile.ZipFile(partial,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(out.rglob('*')):
            if p.is_file():z.write(p,out.name+'/'+p.relative_to(out).as_posix())
    assert partial.stat().st_size<=LIMIT,('ZIP exceeds 400 MB',partial.stat().st_size)
    with zipfile.ZipFile(partial) as z:
        assert z.testzip() is None
        for e in entries:assert hashlib.sha256(z.read(out.name+'/'+e['path'])).hexdigest()==e['sha256']
    partial.replace(archive)
    print(json.dumps({'directory':str(out),'zip':str(archive),'files':len(entries),'folderBytes':actual,'zipBytes':archive.stat().st_size,'limitBytes':LIMIT,'hashes':'PASS','links':'PASS'},ensure_ascii=False))
if __name__=='__main__':main()
