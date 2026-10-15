# Công cụ báo cáo

Chạy từ gốc project. `export_report.ps1` dùng Word để xuất bản hiện hành; `validate_report.py` đọc Word/PDF và render PDF ra `.work/report_review/` bằng PDFium.

`build_report_example.mjs` tạo số liệu ví dụ từ core thật. `capture_report_example.py` cần Chrome riêng ở cổng 9239 và demo tại 127.0.0.1:5173; script chụp minh họa và ghi dữ liệu vào `docs/assets`.

Builder báo cáo cũ được lưu trong kho lịch sử vì chưa bao gồm nội dung cập nhật.
