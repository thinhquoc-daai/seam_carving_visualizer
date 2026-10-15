# Báo cáo hiện hành

- [report.docx](report.docx): bản Word chỉnh sửa; giữ bìa và công thức gốc.
- [report.pdf](report.pdf): xuất từ chính Word, cập nhật mục lục.
- [report.md](report.md): nội dung để tìm kiếm và đối chiếu.
- [report_checks.json](report_checks.json): hash, phép kiểm tra và trạng thái rà trang.

Word/PDF mô tả video tại mốc biên tập 8 phút 17 giây. Bộ nộp là bản để preview, chưa phải xác nhận đã nộp cho giảng viên.

Ngày 15/10, video chính được dựng lại toàn bộ bằng một giọng tiếng Việt tổng hợp cục bộ, dài **11 phút 46 giây**. Lời đọc theo đúng 55 đoạn trong file MD hiện hành, gồm giải thích DP bổ sung. Phần Cọ vẽ/Tẩy/Xóa mask tại **07:16–08:25** quay thao tác thật. Phần bảo vệ điểm ảnh tại **08:34–10:13** có lời đọc đầy đủ và checkpoint thật. Word/PDF 47 trang chưa biên tập lại theo thời lượng mới; cần đọc cùng [cập nhật video](../testing/protection_demo.md), [xác minh video hiện hành](../assets/full_voice_demo/validation.json) và ghi chú VIDEO_UPDATE.txt trong bộ bàn giao.

Xuất PDF trên Windows có Microsoft Word, từ thư mục gốc:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/report/export_report.ps1
python tools/report/validate_report.py --render --write-checks
```

Rà mọi trang trước khi dùng `--reviewed --write-checks`. Cài dependency theo `tools/report/requirements.txt`. Các bản cũ và builder lịch sử được lưu ngoài checkout, không dùng để ghi đè Word hiện hành.
