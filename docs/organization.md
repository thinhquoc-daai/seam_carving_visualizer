# Tổ chức project và bàn giao

Ngày tổ chức: 12/10/2026. Mã ứng dụng trong src, public, QA harness, cấu hình và lockfile giữ nguyên. Tài liệu được chia theo mục đích; bộ nộp được tạo riêng, không sao chép toàn bộ workspace.

| Vùng | Nội dung |
|---|---|
| src, public | Thuật toán, phiên tính, Worker, giao diện và ảnh mẫu |
| qa, testcases | Harness, oracle, dữ liệu và bằng chứng thực nghiệm |
| docs/report | Word, PDF, Markdown và checks |
| docs/reference | Yêu cầu, thuật toán và demo |
| docs/development | Tường thuật xây dựng và prompt |
| docs/testing | Thiết kế testcase, danh mục và đánh giá |
| docs/assets | Hình, dữ liệu ví dụ, thử ảnh thật và xác minh video |
| media | Lời nói, MP3 nguồn và MP4 hiện hành |
| tools/report, tools/video | Công cụ sản xuất và kiểm tra |
| .work | Dependency cục bộ, model, khung hình và file trung gian; không bàn giao |

Các bản trước và QA cũ được lưu tại thư mục project_archive/2026-10-12_organization bên cạnh checkout. Cache npm và hai profile Chrome ghi hình không còn hoạt động đã được dọn. Khung hình video mới, ASR model và dependency dựng phim vẫn giữ trong .work để sửa tiếp. Các PNG trùng của thử nghiệm ảnh thật được giữ vì hồ sơ và công cụ tham chiếu từng tên.

Kết quả QA ngày 06/10/2026 vẫn là mốc lịch sử. Kiểm tra sau tổ chức được ghi riêng trong organization-checks.json; không đổi hash lịch sử để làm kiểm tra qua. File publisher qa/report.py đã đổi đường dẫn tài liệu; chỉ xuất ZIP QA khi truyền --bundle.

```powershell
python tools/check_workspace.py
python tools/package_submission.py --name Bo_nop_2026-10-12
```

Packager dùng danh sách cho phép và kiểm tra hash toàn bộ ZIP. Bộ nộp có Source_code, Video_demo, Testcase và Report. Source chứa một bản dữ liệu để harness chạy nguyên đường dẫn; Testcase chứa bản riêng theo đề, cùng hash. Không kèm ZIP testcase tổng hợp trùng lặp. MP3 nguồn, cache, dependency đã cài và file sản xuất không thuộc bộ nộp.

Video hiện hành giữ nguyên; cải thiện truy vết và cách giải thích DP là công việc tiếp theo. Bìa và quyền truy cập nơi nộp do người thực hiện xác nhận. Bộ này phục vụ preview, chưa phải xác nhận đã nộp cho giảng viên.
