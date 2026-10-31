# Kiểm tra demo bảo vệ điểm ảnh

Mốc: 13/10/2026. Source ứng dụng có thay đổi tại App, CSS và component ProtectionDemo; core DP giữ nguyên. Ảnh `/samples/protection.png` sao chép nguyên byte từ IMG-05.

| Lượt | Input | Kết quả quan sát |
|---|---|---|
| Đối chứng | IMG-05, không mask | Seam [3,3,2,2,1], cost 1255,343 |
| Bảo vệ | Cùng ảnh; mask (2,2) | Seam [2,1,0,0,1], cost 1305,155; D(2,2) = ∞ |
| Xóa có mask | Chạy DP rồi xóa seam | 3 × 5; pixel chuyển từ (2,2) sang (1,2), RGBA 23,43,20,255 và mask giữ nguyên |
| Không khả thi | Bảo vệ cả hàng 2 | Không có seam; 4 × 5, không xóa pixel |

Kết quả so sánh trên UI lấy từ callback kết quả của Worker, không tính ma trận độc lập và không gán sẵn cost/seam. Các nút khởi tạo từ cùng RGB nguồn; không tái sử dụng ảnh đã thu nhỏ làm đối chứng.

Video cập nhật 15/10 dùng một giọng tiếng Việt tạo cục bộ cho toàn bộ 55 đoạn. Phần bảo vệ nằm tại **08:34–10:13** trong [video chính](../../media/video_demo.mp4), có sáu đoạn lời đọc đầy đủ. Hình là checkpoint thực tế có chú thích; không phải quay thao tác liên tục. MP3 nguồn giữ nguyên, lời đọc mới không gửi tới dịch vụ TTS. [Xác minh video chính](../reference/video_demo.json) và [đối chiếu ASR cục bộ](../reference/video_demo.json). Clip 72 giây không lời giữ riêng như bản nháp; [hash của clip nháp](../reference/video_demo.json).

Kiểm tra 37 unit test và build chạy lại. Chưa chạy lại toàn bộ 33 ca UI lịch sử, benchmark hoặc Firefox/Safari/cảm ứng. Bản Vercel cần được cập nhật riêng sau khi chốt source.

Thao tác Cọ vẽ/Tẩy/Xóa mask được quay trực tiếp tại **07:16–08:25**, có lời đọc cùng giọng cục bộ. Xem [kịch bản và kiểm tra thao tác](../testing/brush_eraser_demo.md).

Bản cuối ngày 16/10/2026 giữ các mốc Cọ/Tẩy và bảo vệ trên; bổ sung sáu đoạn công cụ quan sát trước phần QA/kết thúc. Video dài khoảng 13 phút 10 giây. Thông tin hiện hành và hash nằm trong [metadata video](../reference/video_demo.json).
