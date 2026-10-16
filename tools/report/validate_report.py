"""Validate current Word/PDF, render pages and record review without TTS dependencies."""
from pathlib import Path
import argparse,hashlib,json,re,zipfile
from lxml import etree
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2];DOCS=ROOT/'docs/report';OUT=ROOT/'.work/final_cleanup_2026-10-16/report_review'
if not (DOCS/'report.docx').exists():DOCS=ROOT.parent.parent/'Report'
parser=argparse.ArgumentParser();parser.add_argument('--render',action='store_true');parser.add_argument('--reviewed',action='store_true');parser.add_argument('--write-checks',action='store_true');args=parser.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
word=DOCS/'report.docx';pdf=DOCS/'report.pdf';markdown=DOCS/'report.md'
texts=[p.extract_text() or '' for p in PdfReader(pdf).pages];text='\n'.join(texts)
assert len(texts)>=20 and all(len(t.strip())>60 for t in texts);assert '\ufffd' not in text
for value in ['1255.342965895559','697.279617','97/97','33/33','37/37','428','media/video_demo.mp4','Tường thuật quá trình xây dựng demo','GPT 6.1 Sol','GPT 6 Astra','400.000.000','61 đoạn','UI-34']:assert value in text,value
assert 'Video hiện có dài 8 phút 17 giây' not in text and 'Video hiện hành là media/video_demo.mp4, sử dụng media/voice_demo.mp3' not in text
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
with zipfile.ZipFile(word) as z:
    xml=etree.fromstring(z.read('word/document.xml'));maths=len(xml.xpath('//m:oMath',namespaces=ns));tables=len(xml.xpath('//w:tbl',namespaces=ns));figures=len(xml.xpath('//a:blip',namespaces=ns))
    assert (maths,tables,figures)==(9,23,8),(maths,tables,figures)
    assert 'TOC' in ''.join(xml.xpath('//w:instrText/text()',namespaces=ns))
    assert not any(r.get('TargetMode')=='External' and r.get('Type','').endswith('/image') for part in z.namelist() if part.endswith('.rels') for r in etree.fromstring(z.read(part)))
example=json.loads((ROOT/'docs/assets/example.json').read_text(encoding='utf-8'));assert example['coreSha256']==sha(ROOT/'src/core.ts');assert len(example['instructions'])==428
meta=json.loads((ROOT/'docs/reference/video_demo.json').read_text(encoding='utf-8'))
bad=[]
for url in re.findall(r'\]\(([^)]+)\)',markdown.read_text(encoding='utf-8')):
    if not url.startswith(('http:','https:','#')) and not (markdown.parent/url.split('#')[0]).exists():bad.append(url)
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
        pics=[Image.open(OUT/f'page-{j+1:02}.png') for j in range(i,min(i+2,len(texts)))];sheet=Image.new('RGB',(sum(p.width for p in pics)+30,max(p.height for p in pics)+35),'#ddd');draw=ImageDraw.Draw(sheet);x=0
        for k,p in enumerate(pics):draw.text((x+10,8),f'PDF PAGE {i+k+1}',fill='black');sheet.paste(p,(x,35));x+=p.width+30
        sheet.save(OUT/f'review-{i//2+1:02}.png')
data={'schemaVersion':2,'status':'PASS','contentRevisionDate':'2026-10-16','pages':len(texts),'sourceSha256':sha(word),'pdfSha256':sha(pdf),'nativeWordEquations':maths,'tables':tables,'bodyFigures':figures,'brokenMarkdownLinks':bad,'outOfPageGlyphs':outside,'visualReviewComplete':args.reviewed,'visualReviewStatus':'PASS' if args.reviewed else 'PENDING','visuallyReviewedPages':f'1-{len(texts)}' if args.reviewed else None,'reviewMethod':'Native Microsoft Word export with updated TOC; PDFium 110dpi; PDF bounds; stored algorithm example','actualVideoDurationSeconds':meta['durationSeconds'],'videoSha256':meta['videoSha256'],'currentFiles':{'word':'docs/report/report.docx','pdf':'docs/report/report.pdf','video':'media/video_demo.mp4','videoMetadata':'docs/reference/video_demo.json'},'scope':'Report and current-video consistency; application acceptance recorded separately in docs/testing/final_acceptance.json'}
if args.write_checks:(DOCS/'report_checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'PASS','pages':len(texts),'bounds':'PASS','links':'PASS','visualReview':data['visualReviewStatus']},ensure_ascii=False))
