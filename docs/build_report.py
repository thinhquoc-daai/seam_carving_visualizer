"""Build the editable report from verified project evidence using python-docx.

Run with the Codex bundled Python runtime. Export PDF with export_report.ps1.
All numerical example tables and benchmark results are read from saved evidence.
"""
from pathlib import Path
import json,hashlib,math,re
from datetime import datetime
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image,ImageDraw,ImageFont

DOCS=Path(__file__).resolve().parent;ROOT=DOCS.parent;ASSETS=DOCS/'assets'
example=json.loads((ASSETS/'example.json').read_text(encoding='utf-8'))
browser=json.loads((ASSETS/'demo-validation.json').read_text(encoding='utf-8'))
correct=json.loads((ROOT/'qa/results/correctness.json').read_text(encoding='utf-8'))
benchmark=json.loads((ROOT/'qa/results/benchmark.json').read_text(encoding='utf-8'))
ui=json.loads((ROOT/'qa/results/ui.json').read_text(encoding='utf-8'))
gates=json.loads((ROOT/'qa/results/gates.json').read_text(encoding='utf-8'))
unit=json.loads((ROOT/'qa/results/unit.json').read_text(encoding='utf-8'))
manifest=json.loads((ROOT/'testcases/manifest.json').read_text(encoding='utf-8'))
assert browser['status']=='PASS' and correct['summary']['failed']==0 and ui['summary']['failed']==0
assert example['coreSha256']==hashlib.sha256((ROOT/'src/core.ts').read_bytes()).hexdigest()
for path,digest in correct['environment']['fingerprint'].items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path

def fmt(x):return '∞' if x=='Infinity' or (isinstance(x,float) and not math.isfinite(x)) else f'{x:.3f}'
def rgbtext(rgb):return '('+', '.join(map(str,rgb))+')'
def figure_assets():
    f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25)
    fb=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',28)
    im=Image.new('RGB',(1520,580),'white');d=ImageDraw.Draw(im)
    labels=['Ảnh đầu vào 4 × 5','Seam dọc tối ưu','Sau xóa 3 × 5','Mask tại (2,2)']
    seam=example['vertical']['seam'];masked=example['masked']['seam']
    for panel in range(4):
        left=30+panel*380;top=80;size=72
        d.text((left,20),labels[panel],font=fb,fill='black')
        for y,row in enumerate(example['rgb']):
            colors=row if panel!=2 else [c for x,c in enumerate(row) if x!=seam[y]]
            for x,c in enumerate(colors):
                box=(left+x*size,top+y*size,left+(x+1)*size,top+(y+1)*size)
                d.rectangle(box,fill=tuple(c),outline='#ffffff',width=2)
                if panel in [1,3] and x==(seam if panel==1 else masked)[y]:
                    d.rectangle((box[0]+4,box[1]+4,box[2]-4,box[3]-4),outline='#fff000',width=6)
                if panel==3 and (x,y)==(2,2):
                    d.line((box[0]+7,box[1]+7,box[2]-7,box[3]-7),fill='black',width=7)
                    d.line((box[0]+7,box[3]-7,box[2]-7,box[1]+7),fill='black',width=7)
        desc=['Mọi alpha = 255','Vàng là pixel seam','Pixel còn lại giữ RGB','D[2,2] = ∞'][panel]
        d.text((left,460),desc,font=f,fill='black')
    im.save(ASSETS/'example-pixels.png')
figure_assets()

doc=Document();section=doc.sections[0]
section.page_width=Inches(8.5);section.page_height=Inches(11)
section.top_margin=Inches(.85);section.bottom_margin=Inches(.8)
section.left_margin=Inches(1);section.right_margin=Inches(1)
section.header_distance=Inches(.35);section.footer_distance=Inches(.35)
section.different_first_page_header_footer=True
styles=doc.styles
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption']:
    s=styles[name];s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
    s._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
    for link in s._element.findall(qn('w:link')):s._element.remove(link)
    fonts=s._element.get_or_add_rPr().rFonts
    for attr in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
        fonts.attrib.pop(qn('w:'+attr),None)
    for border in s._element.xpath('.//w:pBdr'):border.getparent().remove(border)
styles['Normal'].font.size=Pt(11.5);styles['Normal'].paragraph_format.line_spacing=1.12
styles['Normal'].paragraph_format.space_after=Pt(6)
styles['Title'].font.size=Pt(24);styles['Title'].font.bold=True
styles['Heading 1'].font.size=Pt(16);styles['Heading 2'].font.size=Pt(13)
styles['Heading 3'].font.size=Pt(11.5)
for name in ['Heading 1','Heading 2','Heading 3']:
    styles[name].font.bold=True;styles[name].paragraph_format.keep_with_next=True
    styles[name].paragraph_format.space_before=Pt(12);styles[name].paragraph_format.space_after=Pt(7)
if 'TOC 1' not in styles:styles.add_style('TOC 1',WD_STYLE_TYPE.PARAGRAPH)
styles['TOC 1'].font.name='Times New Roman';styles['TOC 1'].font.size=Pt(11)
styles['TOC 1'].font.color.rgb=RGBColor(0,0,0)
styles['TOC 1'].paragraph_format.space_after=Pt(6)
styles['Caption'].font.size=Pt(10);styles['Caption'].font.italic=True
header=section.header.paragraphs[0];header.text='CS112   |   Trực quan hóa quy hoạch động trong Seam Carving'
header.runs[0].font.size=Pt(9)
footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
footer.add_run('Trang ').font.size=Pt(9)
def field(p,instruction):
    r=OxmlElement('w:r');f=OxmlElement('w:fldChar');f.set(qn('w:fldCharType'),'begin');r.append(f);p._p.append(r)
    r=OxmlElement('w:r');t=OxmlElement('w:instrText');t.set(qn('xml:space'),'preserve');t.text=instruction;r.append(t);p._p.append(r)
    r=OxmlElement('w:r');f=OxmlElement('w:fldChar');f.set(qn('w:fldCharType'),'end');r.append(f);p._p.append(r)
field(footer,' PAGE ')
doc.core_properties.title='Trực quan hóa quy hoạch động trong Seam Carving'
doc.core_properties.subject='Báo cáo bài tập lớn Phân tích và Thiết kế thuật toán'
doc.core_properties.author='Người thực hiện đồ án'
doc.core_properties.keywords='CS112, Seam Carving, Dynamic Programming, DP, AI, thực nghiệm'
md=[];fig_no=0;tab_no=0
def p(text,bold=False,align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    for para in text.strip().split('\n\n'):
        q=doc.add_paragraph();q.alignment=align
        q.add_run(para.replace('\n',' ')).bold=bold;md.append(para.replace('\n',' ')+'\n')
def h(text,level=1):
    if level==1:doc.add_page_break()
    if text=='Mục lục':
        q=doc.add_paragraph(text,style='TOC Heading')
        for run in q.runs:run.font.name='Times New Roman';run.font.size=Pt(16);run.font.bold=True;run.font.color.rgb=RGBColor(0,0,0)
        outline=OxmlElement('w:outlineLvl');outline.set(qn('w:val'),'9');q._p.get_or_add_pPr().append(outline)
    else:q=doc.add_heading(text,level)
    md.append('#'*(level+1)+' '+text+'\n')
def bullet(text):doc.add_paragraph(text,style='List Bullet');md.append('- '+text+'\n')
def table(headers,rows,widths=None,small=10,caption=None):
    global tab_no
    tab_no+=1
    if caption:
        q=doc.add_paragraph(f'Bảng {tab_no}. {caption}',style='Caption');q.paragraph_format.keep_with_next=True
        md.append(f'**Bảng {tab_no}. {caption}**\n')
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    widths=widths or [6.5/len(headers)]*len(headers)
    for col,width in zip(t.columns,widths):col.width=Inches(width)
    for i,header in enumerate(headers):t.rows[0].cells[i].text=str(header)
    for values in rows:
        cells=t.add_row().cells
        for cell,value in zip(cells,values):cell.text=str(value)
    for ri,row in enumerate(t.rows):
        pr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');pr.append(cant)
        if ri==0:repeat=OxmlElement('w:tblHeader');pr.append(repeat)
        for ci,cell in enumerate(row.cells):
            cell.width=Inches(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=cell._tc.get_or_add_tcPr();border=OxmlElement('w:tcBorders')
            for edge in ['top','left','bottom','right']:
                e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');border.append(e)
            tcpr.append(border);margin=OxmlElement('w:tcMar')
            for edge in ['top','left','bottom','right']:
                e=OxmlElement('w:'+edge);e.set(qn('w:w'),'80');e.set(qn('w:type'),'dxa');margin.append(e)
            tcpr.append(margin)
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E5EBF0' if ri==0 else 'FFFFFF' if ri%2 else 'F7F8FA');tcpr.append(shade)
            for q in cell.paragraphs:
                q.paragraph_format.space_after=Pt(2);q.paragraph_format.space_before=Pt(2);q.paragraph_format.line_spacing=1
                q.alignment=WD_ALIGN_PARAGRAPH.LEFT if len(str(q.text))>22 else WD_ALIGN_PARAGRAPH.CENTER
                for r in q.runs:r.font.size=Pt(small);r.bold=ri==0
                if len(rows)<=8 or (len(rows)>15 and ri>=len(rows)-2):
                    q.paragraph_format.keep_with_next=not (ri==len(rows) and ci==len(headers)-1)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)
    md.append('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(str(v).replace('|','\\|').replace('\n','<br>') for v in row)+' |\n' for row in rows))
def code(text):
    lines=text.strip('\n').splitlines()
    for i,line in enumerate(lines):
        q=doc.add_paragraph();q.paragraph_format.space_after=Pt(0);q.paragraph_format.line_spacing=1
        q.paragraph_format.keep_with_next=i<len(lines)-1
        r=q.add_run(line);r.font.name='Consolas';r.font.size=Pt(9)
    doc.add_paragraph();md.append('```text\n'+text.strip()+'\n```\n')
def equation(text,radical=None):
    q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER
    om=OxmlElement('m:oMathPara');m=OxmlElement('m:oMath');om.append(m)
    def run(parent,value):
        r=OxmlElement('m:r');t=OxmlElement('m:t');t.text=value;r.append(t);parent.append(r)
    run(m,text)
    if radical:
        rad=OxmlElement('m:rad');pr=OxmlElement('m:radPr');hide=OxmlElement('m:degHide');hide.set(qn('m:val'),'1');pr.append(hide);rad.append(pr);rad.append(OxmlElement('m:deg'));e=OxmlElement('m:e');run(e,radical);rad.append(e);m.append(rad)
    q._p.append(om);md.append('**Công thức:** '+text+('√('+radical+')' if radical else '')+'\n')
def pic(name,caption,width=6.5):
    global fig_no
    fig_no+=1;q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=q.add_run();r.add_picture(str(ASSETS/name),width=Inches(width))
    q.paragraph_format.keep_with_next=True
    for inline in q._p.xpath('.//wp:docPr'):inline.set('descr',caption)
    q=doc.add_paragraph(f'Hình {fig_no}. {caption}',style='Caption');q.alignment=WD_ALIGN_PARAGRAPH.CENTER
    md.append(f'![Hình {fig_no}. {caption}](assets/{name})\n')

# Cover and opening
q=doc.add_paragraph('BÀI TẬP LỚN',style='Subtitle');q.alignment=WD_ALIGN_PARAGRAPH.CENTER
q=doc.add_paragraph('PHÂN TÍCH VÀ THIẾT KẾ THUẬT TOÁN',style='Subtitle');q.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('\n\n')
q=doc.add_paragraph('Trực quan hóa quy hoạch động\ntrong Seam Carving',style='Title');q.alignment=WD_ALIGN_PARAGRAPH.CENTER
for run in q.runs:run.font.name='Times New Roman';run.font.color.rgb=RGBColor(0,0,0)
border=OxmlElement('w:pBdr');edge=OxmlElement('w:bottom');edge.set(qn('w:val'),'nil');border.append(edge);q._p.get_or_add_pPr().append(border)
q=doc.add_paragraph('Demo tương tác trên pixel ảnh thật',style='Subtitle');q.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('\n')
p('Học phần CS112')
p('Mốc mã nguồn và thực nghiệm ngày 06 tháng 10 năm 2026')
identity_file=DOCS/'report_identity.json'
identity=json.loads(identity_file.read_text(encoding='utf-8')) if identity_file.exists() else {}
for label,key in [('Người thực hiện','name'),('MSSV','student_id'),('Lớp hoặc nhóm','class'),('Giảng viên','lecturer')]:
    if identity.get(key):p(f'{label}: {identity[key]}')
if not identity:p('Thông tin người thực hiện, lớp và giảng viên chưa được cung cấp tại mốc lập báo cáo.')
doc.add_paragraph('\n\n')
p('Bản nguồn Word và bản PDF được tạo từ cùng một nội dung. Số liệu thuật toán, testcase và benchmark có bằng chứng máy đọc đi kèm trong dự án.')
md.insert(0,'# Trực quan hóa quy hoạch động trong Seam Carving\n')
h('Tóm tắt')
p('Đồ án xây dựng demo Seam Carving chạy trong trình duyệt, cho phép đưa ảnh vào, chọn hướng dọc hoặc ngang, đặt vùng bảo vệ và quan sát quy hoạch động trên dữ liệu của ảnh hiện tại. Trọng tâm là quá trình giải: tại mỗi pixel, người dùng thấy các chi phí tiền nhiệm, phép so sánh, giá trị best và chosen, thời điểm ghi D và parent, dòng mã vừa thực thi, lựa chọn điểm cuối và truy vết seam.')
p('Thuật toán DP tìm đường seam có tổng năng lượng nhỏ nhất trên ảnh hiện tại. Năng lượng RGB là đầu vào được chuẩn bị trước; việc xóa pixel được thực hiện bởi hàm removeSeam. Khi giảm nhiều pixel, ứng dụng tính lại năng lượng và chạy lại DP sau mỗi lần xóa. Mask cứng loại các pixel bảo vệ khỏi đường đi.')
p('Ví dụ xuyên suốt dùng IMG-05.png kích thước 4 × 5 từ bộ testcase. Toàn bộ 20 giá trị E, D và parent khớp oracle Python vét cạn; thao tác ghi D tại (2,2), cost cuối và dữ liệu sau xóa cũng được đối chiếu trên demo trình duyệt. Bộ QA hiện có 37 ca Vitest, 97 mục kiểm tra dữ liệu và 33 ca UI đều qua trong phạm vi đã chạy. Báo cáo phân biệt kết quả tự động với các mục cảm ứng thật, trình duyệt khác và đánh giá người dùng chưa thực hiện.')
p('Báo cáo trình bày mô hình, cấu trúc dữ liệu, thiết kế và chứng minh thuật toán, ví dụ theo từng bước, quá trình phát triển cùng AI, thiết kế thực nghiệm và đánh giá. Chương sử dụng AI ghi cả lỗi phát hiện, cách sửa và công cụ kiểm chứng; các thao tác chạy kiểm tra của trợ lý không được quy thành hoạt động độc lập của sinh viên.')
h('Mục lục')
field(doc.add_paragraph(),' TOC \\o "1-1" \\h \\z \\u ')
md.append('Mục lục tự động trong bản Word và PDF.\n')

h('1 Giới thiệu bài toán')
h('1.1 Định hướng và lý do lựa chọn',2)
p('Theo hồ sơ yêu cầu, đồ án được triển khai với hỗ trợ của AI từ giai đoạn khởi tạo. Người thực hiện liên tục điều chỉnh mục tiêu sang việc nhìn thấy DP thực sự xử lý từng pixel của ảnh upload. Đây là lý do lựa chọn có thể kiểm chứng từ trao đổi: bài toán ảnh tạo một đầu vào dễ quan sát; đường seam, bảng chi phí và vùng bảo vệ cho phép nối trực tiếp quyết định thuật toán với vị trí trên ảnh. Hồ sơ chưa xác nhận một lý do cá nhân khác hoặc việc đề tài do giảng viên hay AI đề xuất, nên báo cáo không gán các nguồn động cơ đó.')
p('Seam Carving tạo điều kiện phân tích tính chất con tối ưu và các bài toán con chồng lặp. Mỗi pixel của hàng mới phụ thuộc tối đa ba pixel ở hàng trước; mỗi chi phí được tính một lần rồi tái sử dụng. Qua demo, người xem có thể kiểm tra một quyết định cụ thể thay vì chỉ nhìn ảnh kết quả.')
h('1.2 Nguồn gốc và ứng dụng',2)
p('Seam Carving được Avidan và Shamir công bố năm 2007 như một phương pháp thay đổi kích thước ảnh theo nội dung [1]. Đường seam nối liên tiếp qua ảnh; loại bỏ seam làm giảm một đơn vị chiều rộng hoặc chiều cao. Bài toán có ứng dụng trong điều chỉnh ảnh cho khung hiển thị và biên tập ảnh. Mức giữ nội dung phụ thuộc hàm năng lượng và cách lựa chọn seam.')
p('Đồ án dùng dual gradient RGB với quy tắc quấn vòng ở biên khi tính E, theo đặc tả bài tập Seam Carving của Princeton [2]. Mã lõi tự cài trong TypeScript [3]. Phiên bản này triển khai tìm và xóa seam với mask cứng; không triển khai chèn seam, forward energy hay mô hình nhận biết vật thể.')
h('1.3 Mục tiêu và tiêu chí hoàn thành',2)
bullet('Input: mở PNG/JPEG hoặc ảnh mẫu, chọn hướng xử lý, cỡ cọ và mask bảo vệ.')
bullet('Quá trình: quan sát thao tác DP trên ảnh làm việc thật, dừng hoặc tiếp tục theo từng dòng, pixel hoặc nhịp.')
bullet('Output: xem seam và tổng năng lượng; khi yêu cầu xóa, nhận ảnh nhỏ hơn đúng một pixel mỗi lượt cùng lịch sử.')
bullet('Kiểm chứng: đối chiếu toàn bộ E, D, parent, seam và dữ liệu sau xóa; lưu testcase, oracle, log và mẫu thời gian.')
p('Tiêu chí chính là sự thống nhất giữa dữ liệu đang xử lý và dữ liệu được trực quan. Chất lượng ảnh thu nhỏ là kết quả phụ để xác nhận đường seam đã được áp dụng đúng; đồ án chưa đánh giá định lượng chất lượng thị giác hoặc ngữ nghĩa vật thể.')

h('2 Mô tả và mô hình bài toán')
h('2.1 Phát biểu bài toán',2)
p('Cho ảnh màu I kích thước W × H, một mask nhị phân M có cùng kích thước và một hướng xử lý. Với hướng dọc, hãy tìm một dãy s = (s₀,…,sₕ₋₁), trong đó sᵧ là cột của pixel được chọn ở hàng y, sao cho đường đi liên thông, không qua pixel bảo vệ và có tổng năng lượng nhỏ nhất. Với hướng ngang, mỗi cột chọn một hàng và áp dụng điều kiện tương tự. Nếu không có đường khả thi, trả về không có seam.')
equation('0 ≤ sᵧ < W,   |sᵧ − sᵧ₋₁| ≤ 1,   M[y,sᵧ] = 0')
equation('C(s) = ∑ E(sᵧ,y),   y = 0,…,H−1')
p('Nếu người dùng yêu cầu giảm kích thước, xóa seam tìm được và lặp trên ảnh mới cho tới kích thước đích hoặc cho tới khi mask chặn mọi đường. Mỗi lượt giải tối ưu trên ảnh hiện tại; việc nối các lượt giải không bảo đảm chuỗi xóa tối ưu toàn cục.')
h('2.2 Input và Output',2)
table(['Thành phần','Dữ liệu và ý nghĩa'],[
['Ảnh','PNG/JPEG; decode thành RGBA 8 bit theo thứ tự hàng.'],
['Mask','M = 1 là pixel không được đi qua; M = 0 là pixel có thể xét.'],
['Hướng','Dọc giảm W; ngang giảm H.'],
['Kích thước đích','Số nguyên từ 1 đến chiều hiện tại − 1 trong hướng đang chọn.'],
['Kết quả DP','Seam, cost, E, D, parent; null nếu không có seam khả thi.'],
['Kết quả thao tác ảnh','Ảnh và mask sau xóa; lịch sử tóm tắt; PNG xuất.']],widths=[1.35,5.15],caption='Mô hình đầu vào và đầu ra')
p('Tọa độ (x,y) tính từ góc trên trái, x là cột và y là hàng, đều bắt đầu từ 0. Khi trình bày ma trận, báo cáo viết D[y,x] để tránh nhầm thứ tự. Seam dọc có H phần tử; seam ngang có W phần tử, phần tử thứ x chứa chỉ số hàng.')
h('2.3 Điều kiện và ràng buộc',2)
p('UI nhận PNG/JPEG tối đa 12 MiB (12 × 1024 × 1024 byte). Cạnh dài ảnh làm việc tối đa 640 pixel; ảnh lớn được decode và giảm kích thước trước khi tạo Raster. Tất cả tọa độ, E, D và seam thuộc ảnh làm việc, có thông báo rõ khi giảm độ phân giải. Ảnh IMG-05 nhỏ nên giữ nguyên 4 × 5 và RGB được kiểm tra trùng fixture.')
p('Mask cứng không làm tăng E bằng một hằng số lớn; nó khiến chi phí D của pixel bảo vệ không hữu hạn. Seam không quấn vòng ở biên. Kênh alpha được giữ trong dữ liệu ảnh nhưng không tham gia tính năng lượng. Với W = 1 hoặc H = 1, gradient theo chiều có một phần tử bằng 0. Không xóa seam nếu chiều cần giảm đã bằng 1.')
p('Ứng dụng chỉ upload ảnh; file mask trong bộ testcase dùng cho runner và đối chiếu, không phải một chức năng import mask của UI. Khi minh họa tương tác, người dùng tô đúng vị trí bằng cọ. Cỡ cọ theo pixel ảnh và zoom chỉ thay đổi cách hiển thị, không đổi dữ liệu đầu vào.')
h('2.4 Ví dụ Input và Output',2)
table(['Đầu vào','Kết quả kỳ vọng'],[
['IMG-05; 4 × 5; không mask; dọc','s = [3,3,2,2,1]; cost = 1255.342965895559. Xóa: 3 × 5.'],
['IMG-05; 4 × 5; không mask; ngang','s = [2,1,2,1]; cost = 859.2115398757535. Xóa: 4 × 4.'],
['IMG-05; bảo vệ pixel (2,2); dọc','s = [2,1,0,0,1]; cost = 1305.1548232175312.'],
['Ảnh với toàn bộ pixel được bảo vệ','Không có seam khả thi; giữ nguyên ảnh.']],widths=[2.65,3.85],caption='Ví dụ đầu vào và đầu ra khớp dữ liệu của dự án')

h('3 Thiết kế cấu trúc dữ liệu và thuật toán')
h('3.1 Biểu diễn dữ liệu',2)
p('Raster chứa width, height, data và mask. Các mảng phẳng dùng chỉ số i = yW + x; pixel RGBA nằm ở 4i…4i+3. Kiểu dữ liệu có kích thước cố định giúp truy cập trực tiếp, chuyển dữ liệu cho Worker và kiểm tra byte sau xóa. Ứng dụng không tạo một đồ thị tường minh cho từng pixel.')
table(['Thành phần','Kiểu','Tổ chức và vai trò'],[
['data','Uint8ClampedArray','4WH phần tử R,G,B,A; giá trị 0…255.'],
['mask','Uint8Array','WH phần tử; 0 hoặc 1.'],
['energy','Float64Array','WH năng lượng riêng từng pixel.'],
['dist','Float64Array','WH chi phí tối ưu; khởi tạo ∞.'],
['parent','Int32Array','WH cột tiền nhiệm trong lõi; khởi tạo −1.'],
['seam','number[]','H phần tử trong bài toán dọc đã định hướng.'],
['Cờ quan sát','Uint8Array','Phân biệt đã ghi D, đã ghi parent và đã gửi pixel truy vết.'],
['InstructionEvent','Đối tượng','Dòng nguồn, locals, sự kiện pixel và loại ghi vừa thực hiện.']],widths=[1.25,1.45,3.8],caption='Cấu trúc dữ liệu chính trong core và phiên quan sát')
p('Giá trị ∞ ban đầu không đồng nghĩa với một ô đã được tính là không khả thi. Phiên quan sát dùng cờ ghi riêng; trước dòng gán, D hoặc parent trên UI hiện chưa ghi. Hàng đầu có parent = −1 sau khi đã ghi, biểu thị không có tiền nhiệm, khác với parent chưa được xử lý.')
h('3.2 Chuẩn bị năng lượng từ RGB',2)
p('energyDetailAt lấy hai pixel lân cận theo mỗi trục, tính tổng bình phương chênh lệch R, G, B rồi lấy căn bậc hai. energyOf hoặc bước prepareEnergy tính E cho toàn ảnh hiện tại. Đây là bước chuẩn bị dữ liệu, chưa điền ô D nào [3].')
equation('E(x,y) = ',radical='Δx²(x,y) + Δy²(x,y)')
equation('Δx²(x,y) = ∑ (I꜀(x+1,y) − I꜀(x−1,y))²,   c ∈ {R,G,B}')
equation('Δy²(x,y) = ∑ (I꜀(x,y+1) − I꜀(x,y−1))²,   c ∈ {R,G,B}')
p('Trong công thức, các chỉ số lân cận dùng modulo W hoặc H ở biên. Pixel thuộc vùng đổi màu mạnh thường có E lớn. E là tín hiệu theo gradient và không tự xác định tầm quan trọng ngữ nghĩa của vật thể.')
h('3.3 Ý tưởng quy hoạch động',2)
p('Xem ảnh như một DAG ngầm: mỗi pixel là một đỉnh, trọng số đỉnh là E; cung đi từ hàng y−1 đến hàng y với độ lệch cột tối đa 1. Mọi đường kết thúc ở (x,y) phải đi qua một trong tối đa ba tiền nhiệm. Các đường tới những pixel khác nhau dùng lại cùng chi phí của hàng trước, nên lưu D thay vì liệt kê mọi đường.')
p('Đặt D[y,x] là tổng năng lượng nhỏ nhất của đường hợp lệ từ hàng 0 đến (x,y). P(x) là tập {x−1,x,x+1} nằm trong [0,W−1]. Quy tắc cập nhật trong dự án được xác định như sau [3].')
table(['Điều kiện','Giá trị D[y,x] và parent'],[
['M[y,x] = 1','D = ∞; parent = −1.'],
['M[y,x] = 0 và y = 0','D = E(x,0); parent = −1.'],
['y > 0; có tiền nhiệm hữu hạn','p* = argmin D[y−1,p], p ∈ P(x); D = E(x,y) + D[y−1,p*]; parent = p*.'],
['Mọi tiền nhiệm đều ∞','D = ∞; parent = −1.']],widths=[2.4,4.1],caption='Trạng thái và công thức truy hồi')
p('Các ô được xử lý từ trái qua phải rồi từ trên xuống dưới. Vòng tiền nhiệm duyệt từ cột nhỏ đến lớn và chỉ cập nhật khi value < best; nếu bằng nhau thì giữ lựa chọn trước. Điểm cuối cũng duyệt trái qua phải. Vì vậy quy tắc phá hòa xác định là chọn tiền nhiệm trái nhất và điểm cuối trái nhất trong các lựa chọn bằng chi phí, không phải chọn đường có chỉ số nhỏ nhất từ đầu xuống cuối.')
h('3.4 Mã thuật toán và mã giả',2)
p('DP nằm trong lớp DpStepper của src/core.ts. Đoạn dưới trích các thao tác tính tại hàng y > 0; các dòng gửi checkpoint được lược để đọc rõ phép truy hồi, số dòng vẫn theo source tại mốc báo cáo. UI trích source thật qua sourceTrace.ts; không sử dụng đoạn mã giả này để tính kết quả [3].')
code('\n'.join(f'{r["line"]:>3}  {r["text"].strip()}' for r in example['sourceExcerpt'] if r['line']<=153))
p('Mã giả dưới đây mô tả một lượt tìm seam dọc đầy đủ. Điền D, chọn điểm cuối và truy vết đều nằm trong core; removeSeam dùng đường đã tìm để tạo ảnh mới.')
code('''Khởi tạo D = infinity; parent = -1
for y = 0..H-1:
  for x = 0..W-1:
    if M[y,x] = 1: tiếp tục
    if y = 0: D[y,x] = E[x,y]; tiếp tục
    chọn p trong P(x) có D[y-1,p] nhỏ nhất
    if D[y-1,p] hữu hạn:
      D[y,x] = E[x,y] + D[y-1,p]
      parent[y,x] = p
chọn x có D[H-1,x] hữu hạn nhỏ nhất
if không có x: trả về không có seam
for y = H-1..0:
  seam[y] = x
  x = parent[y,x]
trả về seam và cost''')
h('3.5 Tính đúng đắn',2)
p('Cơ sở: ở hàng đầu, đường tới pixel không bảo vệ (x,0) chỉ chứa pixel đó, nên D[0,x] = E(x,0) là tối ưu. Pixel bảo vệ không có đường hợp lệ và có D = ∞.')
p('Bước quy nạp: giả sử mọi D ở hàng y−1 là chi phí tối ưu tới hàng ấy. Bất kỳ seam hợp lệ tới (x,y) có tiền nhiệm p trong P(x). Nếu phần đường trước đó không tối ưu tới p, thay nó bằng đường rẻ hơn tới p sẽ tạo đường rẻ hơn tới (x,y), mâu thuẫn tính tối ưu. Vì vậy một đường tối ưu tới (x,y) gồm đường tối ưu tới một tiền nhiệm và pixel hiện tại. Chọn tiền nhiệm có D nhỏ nhất rồi cộng E cho kết quả đúng. Nếu mọi tiền nhiệm không khả thi hoặc ô bị bảo vệ thì không thể tạo đường hữu hạn.')
p('Suy ra bằng quy nạp, mọi D sau khi điền bảng đúng theo định nghĩa. Min của hàng cuối là cost tối ưu của seam dọc. Mỗi parent được chọn từ một tiền nhiệm hợp lệ, nên truy vết tạo đường liên thông và không qua mask. Khi không có giá trị hữu hạn ở hàng cuối, không có seam khả thi. Phá hòa không thay đổi giá trị tối ưu, chỉ xác định đường được trả về.')
p('Đối với hướng ngang, phép chuyển vị ánh xạ pixel (x,y) thành (y,x), giữ RGB, mask và quan hệ lân cận. Bài toán trở thành seam dọc trên H × W, nên chứng minh áp dụng tương tự. Các sự kiện trên UI được đổi trở lại tọa độ ảnh gốc.')
h('3.6 Độ phức tạp và vai trò của DP',2)
table(['Công đoạn','Thời gian','Bộ nhớ phụ'],[
['Chuẩn bị E','Θ(WH)','Θ(WH)'],
['Điền D và parent','Θ(WH)','Θ(WH)'],
['Chọn điểm cuối','Θ(W) dọc; Θ(H) ngang','Θ(1) ngoài mảng'],
['Truy vết','Θ(H) dọc; Θ(W) ngang','Θ(H) hoặc Θ(W)'],
['Chuyển vị hoặc xóa seam','Θ(WH)','Θ(WH)']],widths=[2.2,2.2,2.1],caption='Chi phí một lượt trên ảnh hiện tại')
p('Mỗi ô D xét tối đa ba tiền nhiệm, nên lõi DP có Θ(WH) thời gian. Bản này lưu đầy đủ D và parent để trực quan, thay vì chỉ giữ hai hàng chi phí. Số đường có thể tăng theo hàm mũ khi liệt kê; DP tái sử dụng kết quả hàng trước để tránh tính nhiều lần cùng bài toán con.')
equation('Tₖ = Θ(H ∑ (W−i)) = Θ(H(kW − k(k−1)/2)),   i = 0,…,k−1')
p('Công thức trên áp dụng khi xóa k seam dọc, 0 < k < W; với ngang đổi vai trò W và H. Một lượt gồm tính E mới, DP và sao chép ảnh. Dựng đường hiển thị từ parent thêm O(H) hoặc O(W) cho sự kiện cuối mỗi nhịp; chi phí trực quan và lịch UI được tách khỏi độ phức tạp lõi. Lịch sử chỉ lưu O(k) bản ghi tóm tắt, không giữ mọi bảng của các lượt cũ.')

h('4 Ví dụ minh họa khớp demo')
h('4.1 Dữ liệu và quy tắc đối chiếu',2)
p('Ví dụ dùng testcases/images/IMG-05.png, 4 cột và 5 hàng, ảnh nhiễu RGB xác định với seed 117; alpha của mọi pixel bằng 255, không mask. Ảnh này do bộ sinh dữ liệu tạo, không lấy từ một ma trận E tùy ý. Core được chạy trực tiếp để tạo docs/assets/example.json; E, D, parent được đối chiếu đủ 20 ô với oracle Python vét cạn. Dữ liệu browser decode được xác nhận trùng byte fixture.')
p('Các bảng E và D làm tròn ba chữ số sau dấu chấm; UI hiện một chữ số sau dấu chấm. Core dùng Float64; quyết định và tổng cost tính từ số đầy đủ, không cộng các số đã làm tròn. Cột x và hàng y bắt đầu từ 0. Trước khi ghi D, ô chưa xử lý có giá trị khởi tạo ∞ trong core nhưng UI ghi chưa xử lý, không kết luận ô ấy bất khả thi.')
table(['y / x','0','1','2','3'],[[str(y),*[rgbtext(c) for c in row]] for y,row in enumerate(example['rgb'])],widths=[.5,1.5,1.5,1.5,1.5],small=9.5,caption='Toàn bộ RGB của ảnh IMG-05')
pic('example-pixels.png','Ảnh thật được phóng theo từng pixel và các seam tính từ core')
h('4.2 Tính E tại pixel quan sát',2)
p('Chọn pixel (2,2). Hai láng giềng ngang là (1,2) = (92,52,91) và (3,2) = (83,123,150); hai láng giềng dọc là (2,1) = (81,101,97) và (2,3) = (17,239,190). Chênh lệch RGB ngang là (−9,71,59), dọc là (−64,138,93).')
equation('Δx² = (−9)² + 71² + 59² = 8603')
equation('Δy² = (−64)² + 138² + 93² = 31789')
equation('E(2,2) = ',radical='8603 + 31789')
p('E(2,2) = 200.97761069333072. Sau bước prepareEnergy, E có đủ 20/20 pixel, D đã hoàn tất 0/20 pixel và chưa có seam. Bảng E toàn ảnh dưới đây là đầu vào thật cho DP.')
table(['y / x','0','1','2','3'],[[str(y),*[fmt(v) for v in row]] for y,row in enumerate(example['energy'])],caption='Ma trận năng lượng E từ RGB')
h('4.3 Các lần ghi D và parent',2)
p('Core điền theo chỉ số i = yW + x. Bảng sau liệt kê toàn bộ 20 lần hoàn tất pixel. Mỗi dòng xác định ô được ghi, các chi phí tiền nhiệm đã có, parent và D mới. Mọi ô ở các bước trước giữ nguyên; các ô ở các bước sau chưa được xử lý. Vì vậy bảng này xác định trạng thái dữ liệu sau mỗi bước, không chỉ trạng thái cuối.')
table(['Bước','Pixel','E','D tiền nhiệm','parent','D ghi'],[
[str(i+1),f'({c["x"]},{c["y"]})',fmt(c['energy']),'; '.join(f'p={v["x"]}: {fmt(v["value"])}' for v in c['candidates']) or 'Biên bắt đầu',str(c['parent']),fmt(c['distance'])] for i,c in enumerate(example['cells'])],widths=[.45,.65,.75,2.8,.55,1.3],small=9.5,caption='Trạng thái sau từng pixel của lượt DP dọc')
p('Sau các bước 4, 8, 12, 16 và 20, lần lượt có 1, 2, 3, 4 và 5 hàng D được điền. Chẳng hạn, sau bước 8 chỉ hai hàng đầu có các giá trị trong bảng D phía dưới; ba hàng còn lại chưa xử lý. Sau bước 12 thêm hàng y = 2. Một pixel chưa xử lý không được đọc như tiền nhiệm vì DP chỉ đọc hàng trước đã hoàn tất.')
table(['y / x','0','1','2','3'],[[str(y),*[fmt(v) for v in row]] for y,row in enumerate(example['distance'])],caption='Bảng D sau 20 pixel')
table(['y / x','0','1','2','3'],[[str(y),*map(str,row)] for y,row in enumerate(example['parent'])],caption='Bảng parent với giá trị là cột của hàng trước')
h('4.4 Thao tác từng dòng tại pixel 2 2',2)
p('Tại (2,2), i = 10. Ba tiền nhiệm là (1,1), (2,1), (3,1), có D lần lượt 582.997284, 577.648519, 496.302006. Trước quyết định, best = ∞, chosen = −1; D[2,2] và parent[2,2] chưa được ghi. Bảng này mô tả các checkpoint thực, được lưu đầy đủ trong example.json.')
table(['Thao tác','Trạng thái sau thao tác'],[
['Đọc D[1,1]','value = 582.997284; best vẫn ∞; chosen vẫn −1.'],
['So sánh value < best','Đúng; D và parent hiện tại chưa ghi.'],
['best = value','best = 582.997284; chosen vẫn −1.'],
['chosen = px','chosen = 1.'],
['Đọc rồi so sánh D[1,2]','577.648519 < 582.997284 là đúng.'],
['Cập nhật best rồi chosen','best = 577.648519; sau dòng chọn, chosen = 2.'],
['Đọc rồi so sánh D[1,3]','496.302006 < 577.648519 là đúng.'],
['Cập nhật best rồi chosen','best = 496.302006; sau dòng chọn, chosen = 3.'],
['Ghi this.dist[i]','D[2,2] = 200.977611 + 496.302006 = 697.279617; parent chưa ghi.'],
['Ghi this.parent[i]','parent[2,2] = 3, nghĩa là pixel (3,1).'],
['Hoàn tất pixel','dpDone chuyển 10 thành 11; thuật toán tiếp tục (3,2).']],widths=[2.15,4.35],caption='Đọc so sánh chọn và lưu ở pixel quan sát')
p('Đường tối ưu tới (2,2) lúc này là (3,0) → (3,1) → (2,2). Trước thao tác ghi parent, đường vàng phản ánh chosen tạm thời; sau thao tác ghi parent, nó tương ứng quyết định đã lưu. Đường này mới kết thúc ở hàng y = 2, chưa phải seam tối ưu toàn ảnh.')
pic('demo-d-write.png','Mã nguồn thật dừng tại dòng ghi D của (2,2)')
pic('demo-d-state.png','D tại (2,2) đã ghi 697.3 trong khi parent còn chưa ghi',width=3.5)
pic('demo-parent-write.png','Bước tiếp theo dừng tại dòng ghi parent trong core.ts')
pic('demo-parent-state.png','Quyết định đã lưu parent của (2,2) là (3,1)',width=3.5)
h('4.5 Chọn điểm cuối và truy vết',2)
p('Hàng cuối D[4,*] = [1351.560410, 1255.342966, 1269.780598, 1274.261038]. Khi duyệt cột 0…3, min chuyển từ ∞ sang cột 0 rồi sang cột 1; hai cột sau không cải thiện. Điểm cuối là (1,4), cost = 1255.342965895559.')
table(['Thứ tự truy vết','Pixel gán seam','parent đọc','Pixel tiếp'],[
['1','seam[4] = 1','parent[4,1] = 2','(2,3)'],
['2','seam[3] = 2','parent[3,2] = 2','(2,2)'],
['3','seam[2] = 2','parent[2,2] = 3','(3,1)'],
['4','seam[1] = 3','parent[1,3] = 3','(3,0)'],
['5','seam[0] = 3','parent[0,3] = −1','Kết thúc']],widths=[1.1,1.5,2,1.9],caption='Truy vết ngược rồi trả seam theo thứ tự từ trên xuống')
p('Seam dọc cuối là [3,3,2,2,1], đi qua (3,0), (3,1), (2,2), (2,3), (1,4). Độ lệch cột liên tiếp là 0,1,0,1, đều không quá 1. Tổng E của năm pixel bằng cost; mask bằng 0 nên đường hợp lệ. Xem một seam chỉ tìm đường và giữ kích thước 4 × 5.')
pic('demo-seam.png','Kết quả seam dọc và cost trên chính demo IMG-05')
h('4.6 Xóa seam và chạy lại',2)
p('removeSeam xóa đúng một pixel ở mỗi hàng, sao chép các pixel còn lại theo thứ tự và cập nhật mask cùng vị trí. Ảnh 4 × 5 trở thành 3 × 5. Không có nội suy ảnh ở bước này. Phiên DP mới có D hoàn tất 0; E được tính lại vì các pixel lân cận đã đổi.')
table(['Lượt','Kích thước đầu','Seam trên ảnh hiện tại','Cost làm tròn','Kích thước sau'],[
[str(i+1),f'{r["inputWidth"]} × {r["inputHeight"]}',str(r['seam']),f'{r["cost"]:.9f}',f'{r["outputWidth"]} × {r["outputHeight"]}'] for i,r in enumerate(example['rounds'])],widths=[.45,1,2,1.9,1.15],small=9.5,caption='Ba lượt xóa dọc với DP được tính lại mỗi lượt')
p('Seam lượt hai [0,1,2,2,1] dùng tọa độ của ảnh 3 × 5, không phải ảnh đầu vào 4 × 5. Cost và đường khác lượt một là bằng chứng lần chạy mới. Hash byte RGBA sau lượt một được kiểm tra cả bằng runner lẫn trên canvas demo. Dữ liệu hash đầy đủ lưu trong testcases/expected/IMG-05.json và docs/assets/demo-validation.json.')
pic('demo-after-remove.png','Ảnh sau xóa có kích thước 3 × 5 và D khởi tạo lại')
h('4.7 Hướng ngang và mask bảo vệ',2)
p('Trên cùng ảnh gốc, DP ngang trả seam [2,1,2,1], nghĩa là chọn các pixel (0,2), (1,1), (2,2), (3,1), cost = 859.2115398757535. Xóa cho ảnh 4 × 4. Core xử lý bằng chuyển vị; UI hiển thị những tọa độ vật lý này. Hai hướng là hai bài toán chạy theo lựa chọn, không phải mặc định vẽ đồng thời hai seam để xóa.')
p('Nếu bảo vệ duy nhất (2,2), E không đổi nhưng D[2,2] = ∞ và parent = −1. Min ở hàng cuối trở thành D[4,1] = 1305.1548232175312; seam dọc mới là [2,1,0,0,1], tránh pixel được bảo vệ. Các bảng của biến thể được lưu trong example.json. Đây là biến thể do core kiểm chứng; ảnh màn hình trong chương này thuộc lượt không mask.')
h('4.8 Kịch bản tái hiện trên demo',2)
for text in [
'Chạy npm.cmd run dev; chọn từ máy testcases/images/IMG-05.png. Kiểm tra ảnh 4 × 5, hướng DP dọc và không mask.',
'Giữ chế độ Từng dòng lệnh. Chọn Xem pixel rồi chạm pixel (2,2); dùng cửa sổ RGB để xác nhận vị trí. Bấm Xem DP chọn đường trên ảnh: 10 pixel trước điểm chọn được tính, thuật toán dừng trước (2,2).',
'Bấm Bước tiếp để đọc ba tiền nhiệm và theo dõi best/chosen. Dừng tại this.dist[i] = this.energy[i] + best; đối chiếu UI hiện D = 697.3 và parent chưa ghi. Bấm tiếp để thấy parent (3,1).',
'Chọn Xem một seam hoặc chạy hết lượt. Đối chiếu seam [3,3,2,2,1] và cost 1255.3 đã làm tròn trên UI.',
'Chọn Xóa một seam; kiểm tra 3 × 5 và bảng mới chưa điền. Nhập rộng đích 1 rồi Thu nhỏ đến đích để quan sát hai lượt tiếp theo.',
'Reset ảnh gốc, chọn DP ngang và xem seam. Reset lần nữa nếu muốn thử mask: cỡ cọ 1 px, zoom, tô (2,2), rồi chạy dọc để đối chiếu biến thể.']:bullet(text)

h('5 Thiết kế chức năng và giao diện')
h('5.1 Kiến trúc thực thi',2)
p('App.tsx giữ ảnh gốc, ảnh hiện tại, mask, hướng, trạng thái thao tác và lịch sử. ImageLearningLab quản lý điều khiển quan sát; lessonWorker.ts thực thi LearningSession ở Worker; LearningSession sử dụng DpStepper và biến sự kiện lõi thành dữ liệu hiển thị. DecisionStep trình bày quyết định; sourceTrace đọc core.ts?raw để xác định số dòng nguồn. Canvas hiển thị ảnh, mask, tiến độ và các đường đọc từ parent [3].')
code('''Ảnh hoặc thao tác người dùng
  -> App / ImageLearningLab
  -> lessonWorker / LearningSession
  -> energyDetailAt -> DpStepper -> seam
  -> snapshot / dòng mã / bảng D / đường trên Canvas
  -> removeSeam khi có yêu cầu xóa
  -> ảnh mới -> một phiên DP mới''')
p('Phiên quan sát chạy trên toàn ảnh hiện tại. Cửa sổ tối đa 6 × 5 pixel là vùng đọc chi tiết của ảnh đó, không phải một bài toán nhỏ độc lập. Khi chọn điểm quan sát, Worker tính các ô trước điểm đó rồi dừng; hàng hoặc cột trước đã có dữ liệu nên người dùng thấy đúng các chi phí tiền nhiệm.')
h('5.2 Điều khiển và mức chi tiết',2)
p('Ở chế độ từng dòng, stepInstruction tiếp tục generator executeStep tới checkpoint sau thao tác thực tế. Sự kiện mang source, locals và loại ghi; UI tô dòng vừa chạy và tự cuộn. Chế độ pixel hoặc nhanh dùng step để tiêu thụ cùng generator đến sự kiện hoàn tất. Chuyển tốc độ giữa một pixel không tính lại quyết định đã làm.')
p('Các mức chạy là từng dòng, 1, 32, 512 hoặc 4096 pixel mỗi nhịp. Các tác vụ toàn ảnh xem/xóa/thu nhỏ mặc định dùng 4096 pixel mỗi nhịp. Ở chế độ nhanh, giao diện hiện thao tác cuối nhịp; muốn đọc từng thao tác phải dùng từng dòng. Đây là instrumentation các thao tác DP, không phải debugger cho mọi lệnh JavaScript. E chuẩn bị trước và removeSeam không có cùng mức checkpoint.')
p('Đổi ảnh, mask hoặc hướng làm phiên cũ mất hiệu lực. UI không áp dụng reply cũ cho đầu vào mới. Tạm dừng giữ trạng thái đang thực hiện; hủy giữ ảnh đã có; reset khôi phục ảnh gốc và xóa mask cùng lịch sử. Chu trình thu nhỏ đi qua tính D, chọn điểm cuối, truy vết, giữ seam để nhìn rồi xóa và khởi tạo lại.')
h('5.3 Zoom và cọ bảo vệ',2)
p('geometry.ts đổi tọa độ pointer trong hình chữ nhật canvas về pixel ảnh; tỷ lệ hiển thị được tính từ kích thước dữ liệu và kích thước canvas trên màn hình. Zoom trong khoảng 50%…800% so với vừa khung; cọ từ 1…80 pixel ảnh. Nét kéo nội suy giữa các điểm để không đứt quãng.')
p('Trong lúc kéo, mask tạm giữ bằng ref và vẽ trực tiếp lên lớp canvas riêng. Khi pointer kết thúc, commit một mask mới và khởi tạo lại phiên. Việc này giảm cập nhật DOM vùng DP trong một nét. Khung mã và chi tiết có chiều cao cố định với cuộn riêng, hạn chế co giãn khi dữ liệu thay đổi. Chú giải chữ bổ sung nghĩa cho màu và các giá trị không khả thi.')
h('5.4 Các tác vụ ảnh và giới hạn giao diện',2)
p('Các chức năng xem/xóa một seam, thu nhỏ đến đích, lịch sử, xuất PNG và so sánh vẫn có thể truy cập trong phần thao tác ảnh. Trên màn hình nhỏ, vùng ảnh và trực quan DP được xếp theo chiều dọc. Phần so sánh trình bày ảnh gốc cùng kết quả co giãn thông thường và Seam Carving ở kích thước đích. Đồ án dùng chúng để kiểm tra kết quả và cung cấp ngữ cảnh, chưa thực hiện một thí nghiệm chấm chất lượng ảnh với người dùng.')

h('6 Tường thuật quá trình phát triển và sử dụng AI')
h('6.1 Căn cứ và phân công thực tế',2)
p('Chương này tổng hợp development_ai_report.md, ai_prompt_log.md, phản hồi trong hội thoại, source hiện tại và bằng chứng QA [4]. Các giai đoạn được sắp theo diễn tiến yêu cầu; dự án hiện không có lịch sử commit đủ để gán mỗi giai đoạn thành một phiên bản hoặc đo số giờ công. Các câu hỏi lặp được gộp, không tạo thêm hoạt động phát triển không có chứng cứ.')
p('Người thực hiện xác định yêu cầu, phản hồi qua quan sát UI, đặt câu hỏi về DP và yêu cầu kiểm chứng. Trợ lý Codex hỗ trợ phân tích, trực tiếp viết/sửa mã, chạy lệnh và tự động hóa trình duyệt. Bộ QA và báo cáo cũng được trợ lý hỗ trợ soạn và chạy. Không có đủ bằng chứng để nói sinh viên tự đọc hoặc sửa mọi dòng mã, hoặc tự chạy độc lập toàn bộ ca kiểm tra.')
p('Phiên lập báo cáo sử dụng Codex dựa trên GPT-6 theo cấu hình phiên. Định danh và biến thể mô hình của các lượt phát triển trước chưa đủ metadata để xác nhận. Skill design-taste-frontend được sử dụng khi có yêu cầu cải thiện UI; ở công đoạn tài liệu dùng hướng dẫn documents và pdf. React 19, TypeScript 5.9, Vite 6 và Vitest 3 thuộc dependency dự án; phiên bản cài cụ thể nằm trong package-lock.json. Python, Chrome CDP, PowerShell và npm phục vụ kiểm tra. Ứng dụng thành phẩm không gọi API AI để tìm seam.')
h('6.2 Khởi tạo ứng dụng',2)
p('Prompt P00 giao nhiệm vụ xây dựng, chạy, kiểm thử và hoàn thiện ứng dụng ngay trong workspace, yêu cầu React/TypeScript/Vite/Canvas, ảnh mẫu, PNG/JPEG, seam hai hướng, hard mask, điều khiển, xuất ảnh, so sánh và tài liệu. AI tạo lõi Seam Carving, Worker, UI và kiểm thử ban đầu. Việc tách core cho phép kiểm tra bằng dữ liệu nhỏ mà không cần mở giao diện.')
p('Một diễn giải ban đầu giữ chế độ lưới riêng để minh họa DP. Người thực hiện nhận ra ma trận này chưa đồng bộ với ảnh upload (P01). Dù có thể dùng cùng lõi, lưới riêng không đáp ứng ưu tiên quan sát DP ngay trên ảnh cụ thể. Đây là sai lệch yêu cầu được sửa qua phản hồi.')
h('6.3 Đồng bộ ảnh và thao tác bảo vệ',2)
p('P02 yêu cầu đồng bộ ảnh, mask, pixel và thêm zoom; P03 tiếp tục phản hồi rằng phần quan sát vẫn chưa khớp hoàn toàn với ảnh. AI chuyển sang ImageLearningLab trên Raster hiện tại, thống nhất E/D/parent/seam với dữ liệu ảnh và sửa ánh xạ tọa độ trong geometry.ts. Ở bản chốt, vùng 6 × 5 chỉ là cửa sổ vào toàn ảnh; zoom không tạo dữ liệu mới.')
p('Việc kiểm chứng được mở rộng từ tính đúng DP sang đúng nguồn RGB và tọa độ. Unit test kiểm tra zoom/cuộn; UI-07 đối chiếu byte RGB ảnh nhỏ và trạng thái E sẵn sàng nhưng D chưa chạy; UI-14 kiểm tra tọa độ ngang; UI-16 kiểm tra cọ 1 pixel khi zoom chỉ bảo vệ pixel mục tiêu. Bài học thu được là dùng chung hàm thuật toán chưa đủ nếu đầu vào và hệ tọa độ còn khác.')
h('6.4 Làm rõ DP và chu trình nhiều seam',2)
p('P04, P05 và P06 yêu cầu làm nổi bật DP trên ảnh thật, đặt câu hỏi DP có tính E từ RGB hay không và phần nào giảm kích thước. AI điều chỉnh giải thích và UI theo trách nhiệm: energyDetailAt tính E, DpStepper tối ưu đường, removeSeam xóa pixel. Các nhãn E, D và parent cùng thanh quy trình được dùng để thấy từng công đoạn.')
p('P07 phản hồi rằng UI quét seam một lượt rồi thu nhỏ liên tục, chưa thể hiện việc DP chạy lại. Chu trình được đổi thành chuẩn bị E → điền D/parent → chọn điểm cuối → truy vết → giữ seam → xóa → tạo phiên trên ảnh mới. UI-22…UI-24 kiểm tra ảnh/mask sau xóa ở hai hướng; các lượt IMG-05 trong chương 4 cung cấp ví dụ cùng số liệu báo cáo. Không được tái sử dụng seam của ảnh cũ cho các lượt mới.')
h('6.5 Thiết kế UI và hồi quy chức năng',2)
p('P08 yêu cầu dùng taste skill để sửa giao diện đơn giản, thích nghi với trải nghiệm; P09 thu hẹp trọng tâm vào DP. AI tổ chức ảnh/công cụ và vùng thuật toán, đặt mã ngay dưới điều khiển, giảm cửa sổ pixel để đọc giá trị. Các phần ảnh phụ chuyển xuống khu vực thao tác riêng.')
p('Sau đó P10 báo các chức năng ban đầu mất hoặc khó truy cập. AI khôi phục xem/xóa seam, giảm đến đích, pause/cancel/reset, xuất PNG, lịch sử và so sánh. Hồi quy này cho thấy cần kiểm tra yêu cầu trước đó khi thay bố cục. UI-21…UI-30 xác nhận các chức năng chính sau hoàn thiện; tập trung DP không được làm đứt workflow đã chấp nhận.')
h('6.6 Xử lý UX cọ và bố cục',2)
p('P11 chỉ rõ cọ làm UI cập nhật liên tục và section truy vết co giãn khi chạy. AI tách nét cọ tạm khỏi state commit, dùng canvas overlay, rồi giữ chiều cao vùng mã và quyết định. Các lượt nhanh gộp bước thật nhằm giảm tần suất gửi dữ liệu.')
p('UI-19 quan sát 40 sự kiện kéo và không có mutation DOM ở vùng DP trong nét cọ; khi kết thúc chỉ tạo một Worker mới. UI-32 lấy mẫu chiều cao mỗi 20 ms trên desktop và mobile; độ dao động ghi nhận 0 pixel. Đây là phép đo DOM và kích thước section, không đo toàn bộ số render React hoặc FPS. Giới hạn được giữ trong đánh giá để tránh suy rộng kết quả.')
h('6.7 Từ đoạn mã minh họa tới checkpoint thực thi',2)
p('P12 yêu cầu dòng nào thuật toán chạy thì UI phải hiện dòng đó liên tục. AI thay cách tô đoạn mã theo giai đoạn bằng generator executeStep và stepInstruction. Các checkpoint phát sau thao tác đọc, so sánh, chọn, ghi D, ghi parent, chọn điểm cuối hoặc truy vết. sourceTrace trích core.ts thật và giữ số dòng; DecisionStep đọc dữ liệu, locals và nhánh so sánh đang có trong core.')
p('Trong hoàn thiện theo P13, các sai lệch cụ thể được sửa: best/chosen xuất hiện trước khai báo; gộp thời điểm ghi D và parent; nhầm ∞ khởi tạo với ô đã tính; seek đi qua pixel đích; truy vết gửi lặp khi đổi chế độ; tác vụ toàn ảnh quá chậm ở từng dòng; bản đồ E chỉ thấy sau kết quả seam. Cờ ghi, điều kiện dừng, tracePublished và tốc độ mặc định được điều chỉnh theo từng lỗi.')
p('Các test execution, decision, learningSession và sourceTrace kiểm tra thứ tự, snapshot, tọa độ và đổi tốc độ. UI-09…UI-14 kiểm tra trạng thái trên browser. Ví dụ IMG-05 trong lượt viết báo cáo kiểm tra lại dòng ghi D tại (2,2) và parent chưa ghi, rồi dòng tiếp mới ghi parent. Kết quả này thay số liệu ví dụ cũ trong bản tường thuật trước, tránh ghép các ảnh 3 × 3 khác nhau thành một ví dụ.')
h('6.8 Chuẩn hóa QA và hoàn thiện tài liệu',2)
p('Sau P14 đối chiếu yêu cầu học phần và P15 soạn tường thuật, yêu cầu mới giao vai trò QA để chuẩn hóa testcase, thực nghiệm và kết quả đánh giá. AI tạo 26 dataset xác định, oracle Python, runner source thực, harness Chrome và log có fingerprint. Kiểm tra so với vét cạn trên lưới nhỏ, đủ E/D/parent và byte sau xóa làm tiêu chí xác nhận.')
p('QA phát hiện DEF-01: thông báo ảnh bị giảm độ phân giải nằm trong details đã đóng. Lúc đầu kiểm tra text đơn thuần chưa phát hiện khả năng nhìn thấy; tiêu chí được sửa thành checkVisibility. App đưa notice ra ngoài details, UI-05 chạy lại qua. ENV-01 xuất hiện khi Vite watch file tải/chép đang bị khóa trên Windows; tải tạm ra ngoài workspace và bỏ qua thư mục QA/results, testcases trong watcher khắc phục gián đoạn. Lượt UI đầu 30/33 được lưu riêng; lượt chốt 33/33 là kết quả dùng đánh giá.')
p('Các lỗi của script QA như selector sai dấu nháy hoặc Infinity thành null khi qua JSON được sửa trước khi chốt. Chúng không được gọi là lỗi thuật toán. Chỉ sửa tiêu chí để phản ánh yêu cầu thực, giữ bằng chứng thất bại và chạy lại các ca liên quan. Báo cáo này đọc số liệu từ JSON của mốc QA, đồng thời tạo và đối chiếu một ví dụ mới từ core và demo.')
h('6.9 Prompt tiêu biểu và cách kiểm chứng',2)
table(['Prompt','Kết quả nhận được','Kiểm chứng và chỉnh sửa'],[
['P01–P03','Đồng bộ ảnh/mask; zoom','RGB byte, tọa độ và mask 1 pixel; kiểm tra snapshot.'],
['P04–P07','Tách vai trò E/DP/xóa; nhiều lượt','Bảng D/parent; seam và hash sau xóa lặp.'],
['P08–P10','Bố cục tập trung DP; khôi phục chức năng','Responsive; xem/xóa/đích, xuất PNG và so sánh.'],
['P11','Nét cọ tạm; khung cố định','40 move, một commit; lấy mẫu chiều cao 20 ms.'],
['P12–P13','Generator và checkpoint thực','D ghi trước parent; đọc/so sánh; đổi chế độ.'],
['Yêu cầu QA','Dataset, oracle, runner và báo cáo','97/97, 33/33; lỗi có bằng chứng trước/sau.'],
['Yêu cầu report','Nguồn Word/PDF và ví dụ khớp demo','20 ô oracle, 428 checkpoint; D/cost/hash browser.']],widths=[1,2.35,3.15],small=10,caption='Prompt kết quả và hoạt động kiểm chứng')
p('Nguyên văn prompt P00–P15 có trong docs/ai_prompt_log.md. Phụ lục B của báo cáo trích các prompt quyết định và bổ sung hai yêu cầu QA/report của mốc hiện tại. Tài liệu tường thuật trước là bản lịch sử; các phần từng ghi chưa có benchmark hoặc harness đã được hoàn thành ở mốc QA mới này.')
h('6.10 Đánh giá việc dùng AI',2)
p('AI hỗ trợ triển khai nhiều thành phần nhanh nhưng kết quả đầu chưa tự bảo đảm đúng ưu tiên trực quan. Phản hồi của người thực hiện giúp chuyển yêu cầu mơ hồ thành tiêu chí quan sát được. Kiểm tra độc lập, bất biến và dữ liệu byte giúp phát hiện sai lệch kỹ thuật; browser giúp phát hiện vấn đề không hiện trong build.')
p('Giới hạn của hồ sơ là chưa ghi đủ model từng phiên, thời lượng làm việc hoặc thao tác ngoài hội thoại. Báo cáo công bố phần AI trực tiếp thực hiện, lưu prompt và ghi phương pháp kiểm tra. Việc sinh viên hiểu, xác nhận thông tin cá nhân và trình bày bảo vệ cần được thực hiện trực tiếp; không được dùng báo cáo để khẳng định một quá trình tự làm không có chứng cứ.')

h('7 Thiết kế thực nghiệm')
h('7.1 Câu hỏi và tiêu chí đánh giá',2)
p('Thực nghiệm trả lời bốn câu hỏi: seam có tối ưu và hợp lệ không; D/parent và thao tác UI có cùng trạng thái thực không; xóa lặp có cập nhật pixel/mask và chạy lại không; chi phí thời gian của từng công đoạn tăng ra sao trên nhóm dữ liệu xác định. PASS chỉ áp dụng cho ca và tiêu chí đã chạy.')
bullet('Đúng thuật toán: đối chiếu toàn bộ E/D/parent, cost và seam; kiểm tra độ dài, miền chỉ số, liên thông, tránh mask và tổng E.')
bullet('Đúng dữ liệu mới: đối chiếu RGBA/mask SHA-256 sau xóa và seam/cost các lượt sau.')
bullet('Đúng trạng thái quan sát: chưa ghi không hiện như đã ghi; D/parent đúng thứ tự; tọa độ ngang vật lý; reply cũ không được áp dụng.')
bullet('Khả năng thao tác: cọ/zoom, pause/resume/cancel/reset, PNG, bố cục và kích thước section theo tiêu chí tự động.')
h('7.2 Cách xây dựng dữ liệu',2)
p('Bộ sinh qa/generate.py dùng LCG uint32: state = 1664525 × state + 1013904223 modulo 2³²; byte = state >> 24. Seed, kích thước, pattern, mask và hash nằm trong testcases/manifest.json. Dữ liệu vật chất hóa gồm RGBA, mask, PNG/JPEG, oracle và kết quả kỳ vọng; không phụ thuộc ảnh tải từ Internet.')
table(['Nhóm','Số dataset','Mục đích'],[
['DP-01…DP-06','6','E quy định: hòa, đường chéo, corridor, barrier, full mask.'],
['IMG-01…IMG-16','16','RGB thật: 1 pixel, 1 hàng/cột, gradient, noise, alpha, checker, stripe và mask.'],
['PERF-32/64/128/256','4','Noise cùng công thức, không mask, kích thước vuông để đo DP.'],
['File UI bổ sung','5 file','JPEG, ảnh lớn rescale, TXT, PNG hỏng, PNG vượt 12 MiB.']],widths=[1.65,1,3.85],caption='Phân nhóm dữ liệu thử nghiệm')
p('Có 26 dataset, mỗi dataset kiểm tra hai hướng thành 52 ca hướng. Kích thước thuật toán từ 1 × 1 đến 640 × 640; ảnh upload 800 × 600 kiểm tra bước giảm về 640 × 480. Ca DP-* nhận E trực tiếp, PNG đi kèm không biểu diễn E quy định và không dùng làm ví dụ upload. Ca IMG-* tính E từ RGB; IMG-05 được chọn làm ví dụ trong báo cáo.')
p('Mask trong runner được nạp trực tiếp từ fixture. Các ảnh mask PNG chỉ phục vụ đối chiếu hoặc tô thủ công. Bộ dữ liệu có các trường hợp cấm mọi đường, chặn hàng/cột và corridor; trường hợp sai gồm mảng không đúng chiều, seam không liên thông, tọa độ vượt miền hoặc không nguyên, seam qua mask và xóa cột cuối.')
h('7.3 Oracle và sai số',2)
p('qa/reference.py cài độc lập bằng Python, không import source ứng dụng. Với 16 dataset nhỏ không quá 6 × 6, mỗi hướng liệt kê mọi đường hợp lệ và lấy cost nhỏ nhất; phá hòa theo thứ tự từ điểm cuối trở ngược để khớp quy tắc core. Với 10 dataset lớn, oracle dùng cùng recurrence nhưng implementation riêng; đây không phải một thuật toán độc lập khác.')
p('Oracle nén lưu E vật lý, D theo hướng và parent. Runner kiểm tra 20N byte sau giải nén: N float64 E, N float64 D và N int32 parent theo little endian. So sánh seam/parent chính xác; E/D/cost có tolerance 10⁻⁸ + |expected| × 10⁻¹². Infinity được so theo trạng thái không hữu hạn thích hợp. Ảnh và mask sau xóa được so hash byte, không so PNG nén.')
p('Năm kiểm tra biến đổi gồm cộng một hằng số vào E, nhân E với hệ số dương, chuyển vị tương đương, đổi alpha không đổi E và thêm mask không làm giảm cost tối ưu nếu còn đường. Các kiểm tra này bổ sung oracle lớn và không được coi là chứng minh đầy đủ mọi dữ liệu.')
h('7.4 Phương pháp đo thời gian',2)
p('qa/run.mjs bundle source TypeScript thật trong bộ nhớ qua Vite và đo bằng performance.now trên Node. Mỗi cấu hình lõi có 2 warm-up bị loại và 7 mẫu tuần tự. Thời gian đọc dữ liệu/oracle ngoài khoảng đo. Các mốc gồm tính E, chuyển vị, cấp phát, điền D, chọn điểm cuối, truy vết, xóa và tổng. Có 12 cấu hình: 6 kích thước × 2 hướng.')
p('Median là mẫu giữa; p95 dùng nearest rank nên với 7 mẫu bằng max. Benchmark được chạy riêng, không đồng thời build hoặc QA browser. Ngoài lõi, 3 cấu hình LearningSession chạy dọc 4096 pixel mỗi nhịp, 1 warm-up và 5 mẫu, gồm snapshot. Chúng chưa gồm truyền Worker, lịch 32/220 ms, React, Canvas, thời gian đọc của người dùng hoặc FPS.')
h('7.5 QA giao diện và khả năng tái lập',2)
p('qa/browser.py chạy trên Chrome riêng qua CDP, dùng input ảnh thực và thu batch Worker thực để đối chiếu. Script ghi từng ID, expected, observed, status, thời gian và ảnh chụp. Instrumentation chỉ nằm trong tab QA để quan sát message; không sửa source ứng dụng hoặc thay dữ liệu thuật toán.')
p('Kết quả lưu fingerprint source, manifest, harness và input UI. qa/report.py xác nhận fingerprint còn khớp trước khi tổng hợp. Log đầu thất bại do môi trường được lưu cùng bản kiểm tra lại, không bị xóa khỏi lịch sử. Kế hoạch chi tiết và danh mục có trong docs/test_plan.md, docs/testcase_catalog.md, hướng dẫn chạy lại tại qa/README.md [5].')
code('''npm.cmd ci
python -m pip install -r qa/requirements.txt
npm.cmd run qa:data       # tùy chọn nếu dùng dữ liệu đã bàn giao
npm.cmd run qa:gates
npm.cmd run qa:run        # chạy riêng khi đo benchmark
# Mở Vite và Chrome QA theo qa/README.md
npm.cmd run qa:browser
npm.cmd run qa:report''')
p('Bộ QA kiểm tra tự động trong phạm vi xác định; các mục MAN-01 cảm ứng thật, MAN-02 Firefox/Safari, MAN-03 khả năng người dùng giải thích DP và MAN-04 ảnh thực/đánh giá chất lượng thị giác được ghi NOT_RUN. Không dùng ca tự động thay cho những đánh giá này.')

h('8 Kết quả và đánh giá')
h('8.1 Môi trường và mốc đo',2)
env=benchmark['environment']
table(['Thành phần','Ghi nhận'],[
['Mốc correctness và benchmark',env['timestamp']],['Mốc UI',ui['environment']['timestamp']],
['OS',f'{env["os"]} {env["release"]} / {env["arch"]}'],['CPU',env['cpu']],
['CPU logic và RAM',f'{env["logicalCpus"]}; {env["totalMemoryBytes"]/1024**3:.2f} GiB'],['Node',env['node']],
['Python và Chrome','3.14.7; Chrome 154.0.8037.59'],['Viewport','1440 × 1000; 1024 × 1000; 390 × 1000; DPR 1']],widths=[2.3,4.2],caption='Môi trường của lượt QA ngày 06 tháng 10 năm 2026')
h('8.2 Kết quả tính đúng đắn và workflow',2)
table(['Nhóm','Qua / tổng','Không qua'],[
['Vitest hồi quy',f'{unit["numPassedTests"]}/{unit["numTotalTests"]}','0'],
['52 ca hướng trên 26 dataset','52/52','0'],['Đầu vào lõi sai','9/9','0'],['Kiểm tra biến đổi','5/5','0'],['Integrity dataset và file UI','31/31','0'],
['Tổng runner dữ liệu',f'{correct["summary"]["passed"]}/{correct["summary"]["total"]}','0'],['UI Chrome',f'{ui["summary"]["passed"]}/{ui["summary"]["total"]}','0'],['MAN-01…MAN-04','NOT_RUN','Chưa kết luận']],widths=[3.8,1.35,1.35],caption='Kết quả thực tế và cách đếm')
p('Typecheck và production build đều PASS. Kết luận trong phạm vi tự động đã chạy là đạt. 97 mục runner không phải 97 ảnh; 52 ca hướng đã nằm trong 97, không cộng hai nhóm đó lần nữa. Số liệu này không suy ra source coverage 100% hoặc toàn bộ sản phẩm nộp đã đầy đủ.')
p('Đối chiếu kiểm tra mọi E/D/parent của 52 ca; các ca IMG có tới ba lượt xóa ở cả hai hướng, cùng seam/cost và hash RGBA/mask. Unit test bao gồm các lưới nhỏ vét cạn và thời điểm thực thi; UI kiểm tra D ghi trước parent, chuyển chế độ, tọa độ ngang, cọ, input thay đổi và nhiều lượt xóa. Ví dụ IMG-05 đã được kiểm tra lại riêng trong lượt soạn báo cáo, lưu bằng chứng docs/assets/demo-validation.json.')
h('8.3 Số đo thời gian lõi',2)
table(['Dataset','Hướng','Pixel','Điền D ms','Tổng median ms','Tổng p95 ms'],[
[m['id'],'Dọc' if m['direction']=='vertical' else 'Ngang',f'{m["pixels"]:,}',f'{m["stats"]["fillMs"]["median"]:.3f}',f'{m["stats"]["totalMs"]["median"]:.3f}',f'{m["stats"]["totalMs"]["p95"]:.3f}'] for m in benchmark['measurements']],widths=[1.05,.6,.85,1.1,1.5,1.4],small=10,caption='Median và p95 từ bảy mẫu sau warm up')
# Use the actual QA chart without altering its numerical content.
from shutil import copy2
copy2(ROOT/'qa/results/dp-timing.png',ASSETS/'dp-timing.png')
pic('dp-timing.png','Thời gian điền D trên nhóm PERF cùng pattern và không mask')
p('Từ 32 × 32 đến 256 × 256, thời gian DP tăng cùng quy mô pixel; kết quả phù hợp phân tích mỗi ô xét số tiền nhiệm hữu hạn cố định, nhưng một máy và một nhóm dữ liệu chưa tự chứng minh độ phức tạp. IMG-15 có mask và pattern khác, nên không ghép trực tiếp vào đường tăng của nhóm PERF. Hướng ngang thêm chuyển vị và sao chép; JIT, GC và hệ điều hành khiến mẫu biến thiên.')
table(['Dataset','Kích thước','Mẫu sau warm up','Median LearningSession ms'],[
[m['id'],f'{m["width"]} × {m["height"]}',str(m['repetitions']),f'{m["medianMs"]:.3f}'] for m in benchmark['sessionMeasurements']],widths=[1.25,1.35,1.5,2.4],caption='Chi phí phiên trực quan chạy nhanh chưa gồm UI')
p('LearningSession cao hơn lõi vì có sự kiện và snapshot để quan sát. Các số đo không phải độ trễ phản hồi UI hoặc tốc độ khung hình; không cộng lịch chờ trình diễn vào thời gian thuật toán. Mẫu thô, min, max và các mốc chi tiết có trong qa/results/benchmark.json và benchmark.csv [5].')
h('8.4 Trực quan và UX trong phạm vi đã kiểm tra',2)
p('UI-07 xác nhận RGB thật và không điền sẵn D. UI-09…UI-14 kiểm tra checkpoint, tiền nhiệm, seek, pause theo dòng, đổi tốc độ và tọa độ ngang. UI-16…UI-19 kiểm tra cọ/tẩy/clear và số lần tạo phiên trong nét. UI-22…UI-24 so byte RGB sau xóa; UI-26…UI-28 kiểm tra pause/resume/cancel/reset, bỏ reply cũ. UI-29 tải PNG thật và xác nhận signature, kích thước, hash. UI-30 kiểm tra kết quả so sánh cùng kích thước đích.')
p('UI-31 không phát hiện tràn ngang ở ba viewport. UI-32 lấy mẫu section mỗi 20 ms và ghi độ dao động 0 pixel trong workflow đã chạy. Không có exception của ứng dụng ở lượt Chrome chốt. Các kết quả này xác nhận tiêu chí kỹ thuật tương ứng; mức dễ hiểu, thuận tiện và accessibility cần đánh giá người dùng hoặc kiểm tra chuyên biệt thêm.')
h('8.5 Lỗi và kiểm tra lại',2)
table(['ID','Phân loại và hiện tượng','Xử lý và kết quả'],[
['DEF-01','UI Medium; notice rescale nằm trong details đóng.','Đưa ra ngoài details; UI-05 kiểm tra visibility; FIXED_VERIFIED.'],
['ENV-01','QA Medium; watcher EBUSY khi file tải/chép bị khóa.','Tải tạm ngoài workspace; ignore artifact; chạy lại UI 33/33.']],widths=[.7,2.7,3.1],caption='Lỗi có bằng chứng trước sửa và sau kiểm tra lại')
p('qa/results/rescale-before.json và DEF-01-before.png lưu lỗi hiển thị trước sửa; UI-05 và rescale-after.json xác nhận thông báo thấy được. ui-first-attempt.json lưu lượt 30/33 bị server dừng sau tải PNG; vite-first-error.log lưu lỗi môi trường. Báo cáo dùng ui.json của lượt kiểm tra lại, không biến các lỗi môi trường thành lỗi DP.')
h('8.6 Hạn chế và hướng phát triển',2)
bullet('Chỉ đo trên một máy Windows và Chrome headless; chưa kiểm tra Firefox/Safari hoặc cảm ứng thật.')
bullet('Chưa đo FPS, peak memory, code coverage; chưa stress hàng trăm seam hoặc khảo sát người dùng.')
bullet('Dữ liệu tổng hợp từ 1 × 1 đến 640 × 640; chưa có corpus ảnh thực đa dạng màu, EXIF, khuôn mặt và đường thẳng để đánh giá chất lượng.')
bullet('Ảnh làm việc bị giới hạn 640 pixel cạnh dài; số liệu trực quan thuộc ảnh đã chuẩn bị.')
bullet('Chế độ nhanh hiện thao tác cuối nhịp; chuẩn bị E và xóa seam chưa có checkpoint chi tiết như DP.')
bullet('Tối ưu từng seam không bảo đảm chuỗi xóa tối ưu toàn cục; gradient và mask không thay thế phân tích ngữ nghĩa.')
p('Hướng phát triển phù hợp mục tiêu là đánh giá người dùng có đọc đúng D/parent và giải thích quyết định không, mở rộng kiểm tra cảm ứng/accessibility và thêm lưu hoặc phát lại phiên thực thi có fingerprint. Forward energy hoặc so sánh chiến lược lựa chọn seam có thể tạo thêm câu hỏi thuật toán, nhưng chưa được triển khai hoặc thực nghiệm trong bản này.')

h('9 Kết luận và đối chiếu yêu cầu')
p('Đồ án đã ứng dụng DP vào tìm seam năng lượng tối thiểu trên ảnh thật, cho phép nhập dữ liệu, quan sát quá trình và xem kết quả. Vai trò DP thể hiện qua các chi phí tiền nhiệm, D/parent, checkpoint source, chọn điểm cuối và truy vết. Thu nhỏ ảnh được nối với chính kết quả ấy và khởi tạo lại mỗi lần ảnh đổi.')
p('Ví dụ IMG-05 thống nhất RGB, E, toàn bộ 20 ô DP, quyết định tại (2,2), seam cuối và ảnh sau xóa. Kết quả kiểm tra tự động đạt trong phạm vi đã chạy; hạn chế chưa đo và hoạt động chưa thực hiện được ghi rõ. Lịch sử sử dụng AI phản ánh chuỗi yêu cầu, lỗi, sửa và kiểm chứng, không chỉ liệt kê tên công cụ.')
table(['Yêu cầu bài tập lớn','Phần báo cáo hoặc bằng chứng'],[
['Giới thiệu và mô hình Input/Output','Chương 1–2.'],['Cấu trúc dữ liệu, thuật toán, đúng đắn, phức tạp','Chương 3; src/core.ts.'],
['Ví dụ trạng thái từng bước khớp demo','Chương 4; IMG-05; example.json; demo-validation.json.'],
['Thiết kế chức năng và quá trình dùng AI','Chương 5–6; prompt nguyên văn và bảng kiểm chứng.'],
['Thiết kế thực nghiệm và bộ testcase','Chương 7; manifest; docs/test_plan.md; testcase_catalog.md.'],
['Kết quả và đánh giá','Chương 8; log, JSON, CSV và screenshot QA.'],
['Report nguồn và PDF','docs/report.docx và docs/report.pdf từ cùng bản nguồn.'],
['Source code và video demo','Source có trong dự án; video chưa được tạo trong phạm vi lượt viết báo cáo.']],widths=[3.2,3.3],caption='Liên hệ giữa yêu cầu bài toán và sản phẩm')
p('Báo cáo nguồn/PDF là một phần của bộ nộp. Video demo vẫn cần thực hiện với kịch bản chương 4 và giới thiệu đầy đủ chức năng. Thông tin trang bìa cần do người thực hiện cung cấp; không có tên, MSSV hoặc giảng viên tự suy đoán trong bản này.')

h('Phụ lục A Danh mục dữ liệu và bằng chứng')
table(['ID','W × H','Pattern','Mask'],[
[c['id'],f'{c["width"]} × {c["height"]}',c['pattern'],c['mask']] for c in manifest['cases']],widths=[1.3,1.15,2,2.05],small=10,caption='Danh mục đủ 26 dataset')
p('Danh mục từng ca UI, đầu vào sai, expected và kết quả nằm trong docs/testcase_catalog.md và qa/results/ui.json. Các path dưới đây tương đối từ thư mục dự án, có trong bộ source bàn giao.')
table(['Đường dẫn','Vai trò'],[
['testcases/manifest.json','Seed, kích thước và SHA-256 đầu vào.'],
['testcases/expected/IMG-05.json','Cost/seam hai hướng và hash các lượt xóa.'],
['docs/assets/example.json','20 ô, 428 checkpoint core và biến thể mask.'],
['docs/assets/demo-validation.json','RGB browser, checkpoint D và hash sau xóa.'],
['qa/results/correctness.json','97 mục kiểm tra dữ liệu.'],
['qa/results/benchmark.json và .csv','Mẫu thô và thống kê công đoạn.'],
['qa/results/ui.json và screenshots','33 ca UI và bằng chứng hình.'],
['qa/results/gates.json và unit.json','Typecheck, 37 Vitest và build.'],
['docs/development_ai_report.md','Tường thuật lịch sử trước chuẩn hóa QA.'],
['docs/ai_prompt_log.md','Nguyên văn P00–P15.'],
['qa/results/testcase_experiment_bundle.zip','Dữ liệu, script và kết quả QA; cần source app để tái chạy.']],widths=[3.3,3.2],small=10,caption='Bằng chứng dùng trong báo cáo')
p('SHA-256 ảnh PNG IMG-05: '+example['imageSha256'],align=WD_ALIGN_PARAGRAPH.LEFT)
p('SHA-256 core.ts ở mốc ví dụ: '+example['coreSha256'],align=WD_ALIGN_PARAGRAPH.LEFT)

h('Phụ lục B Prompt tiêu biểu nguyên văn')
prompts=[
('Khởi tạo P00','Hãy trực tiếp xây dựng, chạy, kiểm thử và hoàn thiện ứng dụng dưới đây trong workspace hiện tại. Tôi cần sản phẩm hoạt động và tài liệu đủ để hiểu, trình diễn và bảo vệ thuật toán.'),
('Đồng bộ P02','Sau đây là thứ tự sửa lại cấu trúc:\n- Ở phần chế độ học, hãy làm đồng bộ ảnh mask, pixel, để trực quan cách mà thuật toán xử lý phía bên trong như thế nào.\n- Thêm chức năng zoom in, zoom out ảnh, để user có thể vẽ đường bảo vệ một cách dễ dàng mà không bị chiếm quá nhiền phần bảo vệ so với toàn bộ ảnh.'),
('Trực quan thật P04','Thứ tôi cần và chú trọng nhất của đồ án này là trực quan hóa thuật toán, chứ không phải ứng dụng thuật toán sẽ ra sản phẩm như thế nào:\n- Ở đây project đang sử dụng thuật toán quy hoạch động, thì phải trực quan cách nó hoạt động trên từng điểm ảnh, pixel như thế nào. thuật toán chạy ra sao. nó phải là thật chứ không phải mô tả sơ bộ.'),
('Workflow P07','Đây là điều mà UI đang không hiển thị đúng workflow.'),
('Thiết kế P08','Sử dụng taste skill để sửa UI, Mục tiêu là UI đơn giản, bố cục thích nghi với trải nghiệm người dùng nhất có thể.'),
('Hồi quy P10','ủa rồi các chức năng ban đầu đâu mất rồi?'),
('UX P11','sửa phần UX, hiện tại khi thao tác sử dụng các chức năng cọ vẽ, bảo vệ điểm chính của ảnh thì UI bị re-render liên tục, và khi Thuật toán DP chạy thì section truy vết trong UI bị co giãn liên tục trông rất lag'),
('Dòng mã P12','Tôi muốn phần mã thực thi là khi thuật toán chạy dòng nào thì phần UI phải hiện thị dòng đó liên tục, chứ không phải là show đoạn mã nào đơn thuần như vậy'),
('Chuẩn hóa QA','Bạn là một senior Software QA/Tester, sau đây hãy Chuẩn hóa bộ testcase, thực nghiệm và kết quả đánh giá cho project.'),
('Hoàn thiện báo cáo','Bạn là một Technical Reporter, dựa vào project hãy Hoàn thiện report nguồn và PDF, dùng một ví dụ khớp demo. Output sẽ được lưu trong docs')]
for title,text in prompts:
    h(title,2)
    q=doc.add_paragraph();q.paragraph_format.left_indent=Inches(.18)
    r=q.add_run(text);r.italic=True;md.append('> '+text.replace('\n','\n> ')+'\n')
p('P00 ở đây là đoạn mở đầu nguyên văn; toàn bộ yêu cầu khởi tạo dài được lưu trong ai_prompt_log.md. Mã P được gán theo phụ lục lịch sử, không phải ID phiên của công cụ. Những prompt tiếng Việt được giữ nguyên lỗi chính tả để phản ánh đầu vào thực.')

h('Tài liệu tham khảo')
refs=[
'[1] Shai Avidan và Ariel Shamir. Seam Carving for Content-Aware Image Resizing. ACM Transactions on Graphics, 26(3), 2007. Hồ sơ tác giả MERL TR2007-087: https://shadow.merl.com/publications/TR2007-087. Truy cập 06/10/2026.',
'[2] Princeton University. Seam Carving Assignment, COS 226, Spring 2026. Đặc tả dual gradient, quấn vòng ở biên E và seam không quấn vòng. https://www.cs.princeton.edu/courses/archive/spring26/cos226/assignments/seam/specification.php. Truy cập 06/10/2026.',
'[3] Mã nguồn dự án Seam Carving Visualizer tại mốc 06/10/2026: src/core.ts, learningSession.ts, lessonWorker.ts, ImageLearningLab.tsx, DecisionStep.tsx, sourceTrace.ts, App.tsx, geometry.ts; docs/algorithm.md. Thuật toán và chứng minh trong báo cáo được đối chiếu với implementation này.',
'[4] Hồ sơ phát triển của dự án: docs/development_ai_report.md, docs/ai_prompt_log.md và các yêu cầu của người thực hiện trong hội thoại. Dùng làm căn cứ tường thuật, không thay cho lịch sử commit.',
'[5] Bộ QA của dự án tại mốc 06/10/2026: qa/reference.py, generate.py, run.mjs, browser.py, report.py; testcases/manifest.json; docs/test_plan.md, testcase_catalog.md, evaluation.md; qa/results/correctness.json, benchmark.json, ui.json, gates.json, unit.json.',
'[6] Đề bài tập lớn môn Phân tích và Thiết kế thuật toán do người thực hiện cung cấp trong hội thoại. Yêu cầu Input, theo dõi từng bước, Output; source, video, testcase; report nguồn/PDF; tường thuật AI, thực nghiệm và đánh giá.']
for ref in refs:p(ref,align=WD_ALIGN_PARAGRAPH.LEFT)
p('Công bố AI: nội dung, cấu trúc Word và hoạt động đối chiếu/kiểm tra trong lượt hoàn thiện báo cáo được Codex hỗ trợ trực tiếp. PDF được xuất từ bản nguồn Word và kiểm tra trang sau xuất. Các số liệu benchmark được đọc từ lượt QA đã lưu, không được tạo bằng suy đoán.')

doc.save(DOCS/'report.docx')
(DOCS/'report.md').write_text('\n'.join(md),encoding='utf-8')
print(json.dumps({'output':['docs/report.docx','docs/report.md'],'tables':tab_no,'figures':fig_no,'paragraphs':len(doc.paragraphs),'sourceAndExample':'MATCH'},ensure_ascii=False))
