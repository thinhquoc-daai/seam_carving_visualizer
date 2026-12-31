"""Check retained deliverables without relying on local video-production files."""
from pathlib import Path
import ast,hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'qa'))
from paths import resolve_file,TESTCASES
LOCAL_ONLY=('tools/video/','docs/build/','docs/assets/full_voice_demo/','docs/assets/markdown_voice_demo/','docs/assets/video_demo/','docs/assets/brush_eraser_demo/','docs/assets/protection_demo/')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(root=ROOT):
    checks={};bad=[]
    for p in [root/'README.md',*(root/'docs').rglob('*.md'),*(root/'tools').rglob('*.md'),root/'qa/README.md',TESTCASES/'README.md']:
        if not p.exists() or p.is_relative_to(root) and p.relative_to(root).as_posix().startswith(LOCAL_ONLY):continue
        for url in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if not url.startswith(('http:','https:','mailto:','#','data:')) and not (p.parent/url.split('#')[0]).exists():bad.append({'file':str(p),'target':url})
    checks['markdownLinks']={'status':'PASS' if not bad else 'FAIL','broken':bad}
    manifest=json.loads((TESTCASES/'manifest.json').read_text(encoding='utf-8'));count=0
    for c in manifest['cases']:
        for f in c['files'].values():assert sha(resolve_file(f['path']))==f['sha256'];count+=1
        expected=json.loads(resolve_file(c['files']['expected']['path']).read_text(encoding='utf-8'))
        for d in expected['directions'].values():
            f=d['arrays'];assert sha(resolve_file(f['path']))==f['sha256'];count+=1
    for f in manifest['uiFiles'].values():assert sha(resolve_file(f['path']))==f['sha256'];count+=1
    checks['testcaseFiles']={'status':'PASS','checked':count,'datasets':len(manifest['cases'])}
    ui=json.loads((root/'qa/results/ui.json').read_text(encoding='utf-8'));stale=[]
    for p,s in ui['environment']['appSourceSha256'].items():
        if sha(root/'src'/p)!=s:stale.append('src/'+p)
    for name in ['correctness.json','benchmark.json']:
        data=json.loads((root/'qa/results'/name).read_text(encoding='utf-8'))
        for p,s in data['environment']['fingerprint'].items():
            if sha(resolve_file(p))!=s:stale.append(p)
    if sha(root/'qa/browser.py')!=ui['environment']['harnessSha256']:stale.append('qa/browser.py')
    checks['qaFingerprints']={'status':'STALE' if stale else 'PASS','changed':sorted(set(stale))}
    for c in ui['checks']:
        f=c.get('observed',{}).get('file')
        if f:assert sha(root/f)==c['observed']['sha256']
    checks['referencedPngExports']='PASS'
    for p in [*(root/'tools').rglob('*.py'),*(root/'qa').glob('*.py')]:
        if not p.relative_to(root).as_posix().startswith(LOCAL_ONLY):ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    checks['pythonSyntax']='PASS'
    meta=json.loads((root/'docs/reference/video_demo.json').read_text(encoding='utf-8'));video=root/'media/video_demo.mp4'
    if not video.exists():video=root.parent.parent/'Video_demo/video_demo.mp4'
    assert sha(video)==meta['videoSha256'];checks['video']={'status':'PASS','durationSeconds':meta['durationSeconds'],'sha256':meta['videoSha256']}
    assert not bad,bad
    return checks
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False,indent=2))
