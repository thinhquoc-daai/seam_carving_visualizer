# Demo Cọ vẽ, Tẩy và Xóa mask

Quay thao tác ngày 14/10/2026; dựng lại theo lời đọc MD ngày 15/10/2026. Đoạn video ghi thao tác chuột trực tiếp trên ứng dụng local, nạp chính ảnh IMG-05 4 × 5. Không dùng nút preset hoặc gán mask bằng JavaScript. Cỡ cọ 1 pixel, zoom hiển thị 150% để thấy rõ vùng tô; zoom không thay đổi ảnh nguồn.

| Thao tác | Mask sau thao tác | Kết quả |
|---|---|---|
| Kéo Cọ vẽ qua cột 1–2, hàng 2 | (1,2), (2,2) | Hai pixel được bảo vệ |
| Xem một seam | Giữ hai pixel trên | Seam [2,1,0,0,1], cost 1305,155, tránh vùng vừa tô |
| Kéo Tẩy tại (2,2) | Chỉ còn (1,2) | Gỡ đúng phần được quét, giữ phần bảo vệ khác |
| Xem một seam lần nữa | Giữ (1,2) | Seam [3,3,2,2,1], cost 1255,343, đi qua (2,2) đã mở lại |
| Xóa mask | Không còn pixel bảo vệ | Toàn bộ mask được gỡ |

Worker cung cấp dữ liệu để đối chiếu mask và seam sau mỗi thao tác. RGB giữ nguyên byte qua tất cả các lượt, kích thước vẫn 4 × 5; không có lỗi runtime. [Bằng chứng và checkpoint](../reference/video_demo.json).

Trong [video chính](../../media/video_demo.mp4), phần công cụ nằm tại **07:16–08:25**: Cọ vẽ khoảng **07:27**, Tẩy khoảng **07:49**, Xóa mask khoảng **08:14**. Sáu đoạn lời đọc dùng cùng giọng tiếng Việt cục bộ với phần còn lại. Video cắt camera vào panel công cụ nhưng giữ chuyển động chuột và trạng thái UI thật; kết quả ổn định được giữ để đọc.

Phần đối chiếu bảo vệ điểm ảnh và trường hợp chặn mọi seam tiếp theo vẫn dùng checkpoint thật có chú thích. [Xác minh MP4 và âm thanh](../reference/video_demo.json).

Bản cuối ngày 16/10/2026 giữ các mốc Cọ/Tẩy và bảo vệ trên; bổ sung sáu đoạn công cụ quan sát trước phần QA/kết thúc. Video dài khoảng 13 phút 10 giây. Thông tin hiện hành và hash nằm trong [metadata video](../reference/video_demo.json).
