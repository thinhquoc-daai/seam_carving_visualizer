"""Check the current Word/PDF pair and render after native Word export."""
from pathlib import Path
import argparse,hashlib,json,re,zipfile
from lxml import etree
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2];DOCS=ROOT/'docs/report';OUT=ROOT/'.work/report_review'
MARKDOWN=ROOT/'docs/report/report.md'
# Packaged Word/PDF are kept in the sibling Report folder, not duplicated
# inside Source_code. The authored workspace retains its local defaults.
if not (DOCS/'report.docx').exists() and (ROOT.parent.parent/'Report/report.docx').exists():
    DOCS=ROOT.parent.parent/'Report'
parser=argparse.ArgumentParser()
parser.add_argument('--render',action='store_true')
parser.add_argument('--reviewed',action='store_true',help='Confirm visual inspection of every rendered page.')
parser.add_argument('--write-checks',action='store_true')
args=parser.parse_args()
word=DOCS/'report.docx';pdf=DOCS/'report.pdf'
texts=[p.extract_text() or '' for p in PdfReader(pdf).pages];text='\n'.join(texts)
assert len(texts)>=20 and all(len(t.strip())>60 for t in texts)
assert '\ufffd' not in text
for value in ['1255.342965895559','697.279617','97/97','33/33','37/37','428','496,6','media/video_demo.mp4','Tường thuật quá trình xây dựng demo','GPT 6.1 Sol','GPT 6 Astra']:assert value in text,value
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
with zipfile.ZipFile(word) as z:
    xml=etree.fromstring(z.read('word/document.xml'))
    assert len(xml.xpath('//m:oMath',namespaces=ns))==9
    assert len(xml.xpath('//w:tbl',namespaces=ns))==23
    assert len(xml.xpath('//a:blip',namespaces=ns))==8
    assert 'TOC' in ''.join(xml.xpath('//w:instrText/text()',namespaces=ns))
    for part in z.namelist():
        if part.endswith('.rels'):
            rels=etree.fromstring(z.read(part))
            assert not [r for r in rels if r.get('TargetMode')=='External' and r.get('Type','').endswith('/image')]
example=json.loads((ROOT/'docs/assets/example.json').read_text(encoding='utf-8'))
assert example['coreSha256']==hashlib.sha256((ROOT/'src/core.ts').read_bytes()).hexdigest()
assert len(example['cells'])==20 and len(example['instructions'])==428
assert example['vertical']['seam']==[3,3,2,2,1]
assert json.loads((ROOT/'docs/assets/demo-validation.json').read_text(encoding='utf-8'))['status']=='PASS'
bad=[]
for url in re.findall(r'\]\(([^)]+)\)',MARKDOWN.read_text(encoding='utf-8')):
    if not url.startswith(('http:','https:','#')) and not (MARKDOWN.parent/url.split('#')[0]).exists():bad.append(url)
assert not bad,bad
OUT.mkdir(parents=True,exist_ok=True);document=pdfium.PdfDocument(str(pdf));outside=[]
for i,page in enumerate(document):
    tp=page.get_textpage();w,h=page.get_size()
    for j in range(tp.count_chars()):
        l,b,r,t=tp.get_charbox(j)
        if (r-l)*(t-b)>0 and (l<-.5 or b<-.5 or r>w+.5 or t>h+.5):outside.append({'page':i+1,'char':j})
    if args.render:page.render(scale=110/72).to_pil().convert('RGB').save(OUT/f'page-{i+1:02}.png')
    tp.close();page.close()
document.close();assert not outside,outside[:5]
if args.render:
    for i in range(0,len(texts),2):
        pics=[Image.open(OUT/f'page-{j+1:02}.png') for j in range(i,min(i+2,len(texts)))]
        sheet=Image.new('RGB',(sum(p.width for p in pics)+30,max(p.height for p in pics)+35),'#ddd');d=ImageDraw.Draw(sheet);x=0
        for k,p in enumerate(pics):d.text((x+10,8),f'PDF PAGE {i+k+1}',fill='black');sheet.paste(p,(x,35));x+=p.width+30
        sheet.save(OUT/f'review-{i//2+1:02}.png')
prior=json.loads((DOCS/'report_checks.json').read_text(encoding='utf-8'))
prior.update(status='PASS',pages=len(texts),sourceSha256=hashlib.sha256(word.read_bytes()).hexdigest(),pdfSha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),contentRevisionDate='2026-10-12',nativeWordEquations=9,tables=23,bodyFigures=8,brokenMarkdownLinks=bad,outOfPageGlyphs=outside,visualReviewComplete=args.reviewed,visualReviewStatus='PASS' if args.reviewed else 'PENDING',reviewMethod='Native Microsoft Word export with TOC update; PDFium 110dpi; PDF bounds; stored algorithm example',narrationSha256=hashlib.sha256((ROOT/'media/thuyet_minh_bo_sung.md').read_bytes()).hexdigest(),narrationWhitespaceUnits=len((ROOT/'media/thuyet_minh_bo_sung.md').read_text(encoding='utf-8').split()),actualSourceAudioDurationSeconds=496.58775,actualVideoDurationSeconds=496.6,currentFiles={'word':'docs/report/report.docx','pdf':'docs/report/report.pdf','markdown':'docs/report/report.md','narration':'media/thuyet_minh_bo_sung.md','audio':'media/voice_demo.mp3','video':'media/video_demo.mp4'})
prior.pop('visualReviewAssignments',None)
prior['narrationChecks']['realImageExperiment']='docs/assets/real_image_demo/run.json'
prior['narrationChecks']['scope']='Current narration hash; original experiment narration hash remains historical.'
if args.reviewed:prior['visuallyReviewedPages']=f'1-{len(texts)}, 110dpi PDFium renders'
if args.write_checks:(DOCS/'report_checks.json').write_text(json.dumps(prior,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'status':'PASS','pages':len(texts),'bounds':'PASS','links':'PASS','visualReview':prior['visualReviewStatus']},ensure_ascii=False))
