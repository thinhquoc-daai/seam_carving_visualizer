# Báo cáo nguồn và PDF

## File bàn giao

- [report.docx](report.docx): bản nguồn Word có thể chỉnh sửa, bảng và công thức Word, mục lục tự động.
- [report.pdf](report.pdf): PDF xuất từ chính bản Word sau khi cập nhật mục lục.
- [report.md](report.md): nội dung dạng văn bản để tìm kiếm và đối chiếu; số trang mục lục thuộc bản Word/PDF.
- [report_checks.json](report_checks.json): hash bản nguồn/PDF, kiểm tra nội dung và trạng thái rà trang.
- [assets/example.json](assets/example.json): số liệu từ core thật của IMG-05, đủ 20 ô và 428 checkpoint.
- [assets/demo-validation.json](assets/demo-validation.json): xác nhận RGB, checkpoint D, cost và pixel sau xóa trên browser.

Ảnh chính là `testcases/images/IMG-05.png`, 4 × 5, RGB opaque, không mask. Seam dọc `[3,3,2,2,1]`, cost `1255.342965895559`. Chương 4 hướng dẫn thao tác để tái hiện trên demo. Biến thể mask bảo vệ duy nhất (2,2) được kiểm chứng trong core; ảnh màn hình minh họa lượt không mask.

## Thông tin còn cần cung cấp

Trang bìa chưa có họ tên, MSSV, lớp/nhóm và giảng viên vì chưa nhận được thông tin. Có thể sửa trực tiếp trong Word rồi xuất lại. Video demo chưa được tạo trong lượt hoàn thiện report.

## Sửa bản nguồn và xuất PDF

Trên Windows có Microsoft Word:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File docs/export_report.ps1
```

Script mở riêng bản report, cập nhật mục lục/số trang, lưu bản nguồn và xuất PDF. Script đặt Word ở trạng thái ẩn và đóng tài liệu do nó mở.

## Tái tạo từ dữ liệu dự án

`build_report.py` là nguồn xây dựng nội dung có đọc dữ liệu QA thật; nó tạo lại Word và Markdown, ghi đè bản cũ. Nếu đã sửa trực tiếp Word, dùng thao tác xuất PDF ở trên để giữ chỉnh sửa; chỉ tái tạo bằng builder khi muốn dùng lại nội dung trong script.

Dependency tạo nguồn: python-docx 1.2.0, Pillow 12.2.0. Dependency xác minh: pypdf 6.10.0, lxml, pypdfium2. Môi trường tạo bản bàn giao dùng Python và dependency được đóng gói cùng Codex; không cần cài LaTeX. Nếu tái tạo trên máy khác, dùng môi trường Python có những package tương ứng và font Times New Roman/Arial.

```powershell
node docs/build_report_example.mjs
python docs/build_report.py
powershell -NoProfile -ExecutionPolicy Bypass -File docs/export_report.ps1
python docs/validate_report.py --render
```

`capture_report_example.py` cần Chrome riêng có cổng debug 9239 và app tại 127.0.0.1:5173. Nó upload IMG-05, điều khiển demo và ghi ảnh/bằng chứng trong `docs/assets`; không sửa source. Có thể dùng production preview để tránh watcher theo dõi file Word đang khóa. Không cần chạy lại nếu vẫn dùng nguyên ảnh minh họa bàn giao.

`validate_report.py --render` cần Poppler; đường dẫn mặc định trỏ tới runtime Codex của máy tạo báo cáo, cần đổi nếu chạy trên máy khác. Sau khi rà hết trang đã render, `--reviewed` ghi nhận việc rà trang; cờ này là xác nhận của người kiểm tra, không phải phép kiểm tra thị giác tự động.

## Căn cứ và giới hạn

Báo cáo dùng bộ QA ngày 06/10/2026: 37/37 Vitest, 97/97 mục runner, 33/33 UI Chrome. Không rerun benchmark chỉ để viết report. Các mốc thực nghiệm và giới hạn chưa đo nằm trong chương 7–8 và [evaluation.md](evaluation.md). Mã ứng dụng không thay đổi trong lượt hoàn thiện báo cáo này.

LaTeX và LibreOffice chưa có trên máy tạo; pipeline render của skill không chạy được vì thiếu soffice. Bản bàn giao được xuất bằng Microsoft Word 16 và render toàn bộ PDF bằng Poppler để kiểm tra. Tài liệu giữ cả công bố AI hỗ trợ soạn báo cáo, prompt và hoạt động kiểm chứng.
