"""Read-only checks for organized source, fixture integrity and document links."""
from pathlib import Path
import json,re,hashlib,ast
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(root=ROOT):
    checks={};bad=[]
    paths=[root/'README.md',*list((root/'docs').rglob('*.md')),*list((root/'media').glob('*.md')),*list((root/'tools').rglob('*.md')),root/'qa/README.md',root/'testcases/README.md']
    for p in paths:
        if not p.exists():continue
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if target.startswith(('http:','https:','mailto:','#','data:')):continue
            if not (p.parent/target.split('#')[0]).exists():bad.append({'file':p.relative_to(root).as_posix(),'target':target})
    checks['markdownLinks']={'status':'PASS' if not bad else 'FAIL','broken':bad}
    ui=json.loads((root/'qa/results/ui.json').read_text(encoding='utf-8'))
    stale=set()
    for p,s in ui['environment']['appSourceSha256'].items():
        if sha(root/'src'/p)!=s:stale.add('src/'+p)
    for name in ['correctness.json','benchmark.json']:
        data=json.loads((root/'qa/results'/name).read_text(encoding='utf-8'))
        for p,s in data['environment']['fingerprint'].items():
            if sha(root/p)!=s:stale.add(p)
    if sha(root/'qa/browser.py')!=ui['environment']['harnessSha256']:stale.add('qa/browser.py')
    checks['historicalSourceAndHarnessFingerprints']='STALE' if stale else 'PASS'
    if stale:checks['historicalQaNotCertifiedForCurrentSource']=sorted(stale)
    manifest=json.loads((root/'testcases/manifest.json').read_text(encoding='utf-8'));count=0
    for c in manifest['cases']:
        for f in c['files'].values():assert sha(root/f['path'])==f['sha256'];count+=1
        expected=json.loads((root/c['files']['expected']['path']).read_text(encoding='utf-8'))
        for direction in expected['directions'].values():
            arrays=direction['arrays'];assert sha(root/arrays['path'])==arrays['sha256'];count+=1
    for f in manifest['uiFiles'].values():assert sha(root/f['path'])==f['sha256'];count+=1
    checks['testcaseFiles']={'status':'PASS','checked':count,'datasets':len(manifest['cases'])}
    for c in ui['checks']:
        exported=c.get('observed',{}).get('file')
        if exported:assert (root/exported).exists();assert sha(root/exported)==c['observed']['sha256']
    checks['referencedPngExports']='PASS'
    for p in [*(root/'tools').rglob('*.py'),*(root/'qa').glob('*.py')]:ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    checks['pythonSyntax']='PASS'
    assert not bad,bad
    return checks
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False,indent=2))
