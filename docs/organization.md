# Tổ chức repo và bộ bàn giao

Bản ngày 16/10/2026 giữ mã ứng dụng trong src/public, bộ QA và testcase, báo cáo, tài liệu thuật toán và bằng chứng thực nghiệm. Video cuối ở media/video_demo.mp4; metadata gọn ở docs/reference/video_demo.json.

Công cụ dựng phim, lời thoại/âm thanh rời, clip nháp, ảnh sản xuất và model đã bỏ theo dõi khỏi Git; file trên máy được giữ để chỉnh sửa về sau. .work, node_modules, dist và submission tiếp tục được ignore. Không cần các thành phần này trong bản nộp.

`python tools/package_submission.py --output <thu_muc_ban_giao_moi>` tạo thư mục riêng gồm Source_code, Video_demo, Testcase và Report, đồng thời tạo ZIP. Bộ testcase chỉ có một bản tại Testcase/testcases; QA trong source tự tìm dữ liệu ở vị trí này. Không sao chép model, cache, MP3, clip nháp hoặc script dựng video.

Packager kiểm tra link tài liệu, hash từng file và CRC của ZIP; chặn cả thư mục và ZIP vượt 400.000.000 byte. Dùng `python tools/check_workspace.py` để đối chiếu các thành phần giữ lại. [Kiểm tra bản cuối](testing/final_acceptance.json) ghi kết quả cài dependency, typecheck, test, build và bộ dữ liệu trên bản đóng gói.

Các hồ sơ lịch sử giữ mốc kiểm tra ban đầu; kết quả mới được ghi riêng. Việc nộp hoặc chia sẻ qua dịch vụ lưu trữ cần thực hiện với quyền tải toàn bộ sản phẩm trước hạn.
