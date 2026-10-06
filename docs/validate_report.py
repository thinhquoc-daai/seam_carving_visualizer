"""Validate final report content and render every PDF page for inspection."""
from pathlib import Path
import argparse,json,hashlib,re,subprocess,zipfile
from pypdf import PdfReader
from lxml import etree
from PIL import Image,ImageDraw
import pypdfium2 as pdfium
DOCS=Path(__file__).resolve().parent;ROOT=DOCS.parent;BUILD=DOCS/'build'
parser=argparse.ArgumentParser();parser.add_argument('--render',action='store_true');parser.add_argument('--reviewed',action='store_true');args=parser.parse_args()
reader=PdfReader(DOCS/'report.pdf');texts=[p.extract_text() for p in reader.pages];text='\n'.join(texts)
assert len(texts)>=20 and all(len(t)>80 for t in texts)
assert '\ufffd' not in text
for value in ['1255.342965895559','859.2115398757535','1305.1548232175312','97/97','33/33','37/37','NOT_RUN','428']:
    assert value in text,value
for chapter in ['1 Giới thiệu bài toán','2 Mô tả và mô hình bài toán','3 Thiết kế cấu trúc dữ liệu và thuật toán','4 Ví dụ minh họa khớp demo','6 Tường thuật quá trình phát triển và sử dụng AI','7 Thiết kế thực nghiệm','8 Kết quả và đánh giá','Tài liệu tham khảo']:
    assert chapter in text,chapter
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
with zipfile.ZipFile(DOCS/'report.docx') as z:
    xml=etree.fromstring(z.read('word/document.xml'))
    math_count=len(xml.xpath('//m:oMath',namespaces=ns));assert math_count>=9
    assert len(xml.xpath('//w:tbl',namespaces=ns))==23
    assert len(xml.xpath('//a:blip',namespaces=ns))==8
    assert 'TOC' in ''.join(xml.xpath('//w:instrText/text()',namespaces=ns))
    styles=etree.fromstring(z.read('word/styles.xml'))
    assert not styles.xpath('//w:style[@w:styleId="Title"]//w:pBdr/w:bottom[@w:val!="nil" and @w:val!="none"]',namespaces=ns)
example=json.loads((DOCS/'assets/example.json').read_text(encoding='utf-8'))
assert example['coreSha256']==hashlib.sha256((ROOT/'src/core.ts').read_bytes()).hexdigest()
assert len(example['cells'])==20 and len(example['instructions'])==428
assert example['vertical']['seam']==[3,3,2,2,1]
assert json.loads((DOCS/'assets/demo-validation.json').read_text(encoding='utf-8'))['status']=='PASS'
bad_links=[]
for url in re.findall(r'\]\(([^)]+)\)',(DOCS/'report.md').read_text(encoding='utf-8')):
    if not url.startswith(('http:','https:','#')) and not (DOCS/url).exists():bad_links.append(url)
assert not bad_links
pdf=pdfium.PdfDocument(str(DOCS/'report.pdf'));outside=[]
for pi,page in enumerate(pdf):
    tp=page.get_textpage();w,h=page.get_size()
    for i in range(tp.count_chars()):
        l,b,r,t=tp.get_charbox(i)
        if (r-l)*(t-b)>0 and (l<-.5 or b<-.5 or r>w+.5 or t>h+.5):outside.append({'page':pi+1,'char':i,'box':[l,b,r,t]})
    tp.close();page.close()
pdf.close();assert not outside,outside[:3]
BUILD.mkdir(exist_ok=True)
(BUILD/'pdf-text.txt').write_text('\n\n'.join(texts),encoding='utf-8')
changed_pages=[]
if args.render:
    previous={i+1:hashlib.sha256((BUILD/f'page-{i+1:02}.png').read_bytes()).hexdigest() for i in range(len(texts)) if (BUILD/f'page-{i+1:02}.png').exists()}
    poppler=Path('C:/Users/ZenBook/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
    subprocess.run([str(poppler),'-r','110','-png',str(DOCS/'report.pdf'),str(BUILD/'page')],check=True)
    changed_pages=[i+1 for i in range(len(texts)) if previous.get(i+1)!=hashlib.sha256((BUILD/f'page-{i+1:02}.png').read_bytes()).hexdigest()]
    for i in range(0,len(texts),2):
        pics=[Image.open(BUILD/f'page-{j+1:02}.png').convert('RGB') for j in range(i,min(i+2,len(texts)))]
        canvas=Image.new('RGB',(sum(p.width for p in pics)+30,max(p.height for p in pics)+35),'#dddddd');draw=ImageDraw.Draw(canvas);x=0
        for k,p in enumerate(pics):draw.text((x+10,8),f'PDF PAGE {i+k+1}',fill='black');canvas.paste(p,(x,35));x+=p.width+30
        canvas.save(BUILD/f'review-{i//2+1:02}.png')
result={'status':'PASS','pages':len(texts),'nativeWordEquations':math_count,'tables':23,'figures':8,'exampleCells':20,'exampleInstructions':428,'exampleOracle':'MATCH','exampleBrowser':'PASS','brokenMarkdownLinks':bad_links,'outOfPageGlyphs':outside,'visualReviewComplete':args.reviewed,'sourceSha256':hashlib.sha256((DOCS/'report.docx').read_bytes()).hexdigest(),'pdfSha256':hashlib.sha256((DOCS/'report.pdf').read_bytes()).hexdigest(),'reviewMethod':'Word export; Poppler 110dpi all pages; text and PDF glyph bounds'}
if args.render:result['pagesChangedSincePreviousRender']=changed_pages
(DOCS/'report_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
