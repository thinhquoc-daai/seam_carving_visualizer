# Trình diễn quy hoạch động trên ảnh

1. Chọn ảnh mẫu. Chỉ E đã chuẩn bị và bộ đếm DP = 0: E là đầu vào; DP chưa chạy.
2. Bấm **Bước tiếp** nhiều lần ở chế độ từng dòng. Quan sát khai báo pixel, best/chosen, kiểm tra mask, biên bắt đầu, best = 0, ghi D rồi ghi parent. Khung mã tô sáng đúng thao tác vừa chạy trong `core.ts`; D chưa hiện trước dòng ghi D, parent chưa hiện trước dòng ghi parent.
3. Chọn **Làm lại**, chạm một pixel giữa ảnh, bấm **Xem DP chọn đường trên ảnh**. Thuật toán tính các pixel trước đó rồi dừng ngay trước pixel đã chọn. Bấm **Bước tiếp** để bắt đầu quyết định tại chính pixel này.
4. Theo từng dòng, đối chiếu tiền nhiệm chưa đọc/đang xét/đã đọc, phép so sánh, best và chosen tạm thời, E hiện tại, D được ghi rồi parent được lưu. Đường vàng là phương án tạm thời cho tới khi ghi parent. D là chi phí cả đường đi, không phải năng lượng riêng của pixel.
5. Bấm **Chạy lượt này**. Quan sát pixel, đường đi, bảng D và mã cùng cập nhật. Tạm dừng rồi tiếp tục; tăng tốc để chạy hết ảnh. Ở chế độ nhanh, khung mã hiển thị thao tác cuối của mỗi nhịp.
6. Khi DP điền xong bảng, quan sát chọn điểm cuối có D nhỏ nhất và truy vết seam. Chỉ tổng năng lượng kết quả; ảnh giữ nguyên kích thước.
7. Đổi hướng ngang hoặc tô mask để chạy lại trên đầu vào mới. Pixel bảo vệ giữ D = ∞; mask phủ hết ảnh làm không có seam khả thi.

Toàn bộ minh họa lấy từ lần chạy thật trên pixel ảnh. Không sử dụng ma trận ví dụ tách rời.

## Demo riêng: bảo vệ điểm ảnh

Bấm **Ví dụ bảo vệ điểm ảnh** ở vùng đầu vào. Ảnh PNG là chính IMG-05 của bộ testcase, 4 × 5 pixel. Tọa độ bắt đầu từ 0.

1. **Chạy chưa bảo vệ**: Worker tính seam `[3,3,2,2,1]`, cost 1255,343; seam đi qua (2,2).
2. **Bảo vệ pixel (2,2)**: chạy lại cùng RGB với mask tại đúng pixel này. Seam là `[2,1,0,0,1]`, cost 1305,155; ô D(2,2) là ∞. Đối chiếu hai kết quả đã chạy trong bảng phía trên ảnh.
3. **Xóa seam, giữ pixel**: chạy DP có mask và xóa seam. Ảnh còn 3 × 5; pixel (2,2) cũ chuyển sang (1,2). Thông báo giữ pixel chỉ hiện khi RGBA và mask thực tế của ảnh sau xóa khớp nguồn.
4. **Bảo vệ cả hàng 2**: không còn seam dọc hợp lệ; không xóa ảnh. Quan sát hàng bị cấm và D = ∞ phía sau.

Mỗi nút trên khởi tạo từ cùng ảnh gốc của ví dụ. Với ảnh của người dùng, **Cọ vẽ**, **Tẩy**, **Xóa mask** vẫn điều khiển mask thật. Lớp hiển thị **Mask** chỉ bật/tắt màu phủ, không gỡ bảo vệ.

Video chính [video_demo.mp4](../../media/video_demo.mp4) trình bày đoạn này tại **08:34–10:13**, có lời đọc đầy đủ. Toàn bộ video dùng cùng một giọng tiếng Việt tổng hợp cục bộ. Hình bảo vệ là checkpoint thật có chú thích; MP3 nguồn giữ nguyên. [Mốc video](video_demo.json) và [hồ sơ xác minh](video_demo.json).

## Thử chu trình thu nhỏ

Trong **Thao tác ảnh**, chọn **Xem một seam** để chạy một lượt mà không xóa. Các thao tác này tự chọn 4096 pixel/nhịp; có thể đổi về từng dòng để quan sát. Chọn **Xóa một seam** hoặc nhập kích thước đích và chọn **Thu nhỏ đến đích**: quan sát DP hoàn tất, seam được giữ lại rồi xóa, kích thước giảm đúng một pixel và bảng D khởi tạo lại trên ảnh mới. Thanh quy trình phản ánh từng giai đoạn. Thử tạm dừng, tiếp tục, hủy; mở lịch sử để đối chiếu từng lượt. Mở bảng so sánh phía dưới, tải PNG hoặc reset ảnh gốc.

Thao tác Cọ vẽ/Tẩy/Xóa mask được quay trực tiếp tại **07:16–08:25**, có lời đọc cùng giọng cục bộ. Xem [kịch bản và kiểm tra thao tác](../testing/brush_eraser_demo.md).

Bản cuối ngày 16/10/2026 giữ các mốc Cọ/Tẩy và bảo vệ trên; bổ sung sáu đoạn công cụ quan sát trước phần QA/kết thúc. Video dài khoảng 13 phút 10 giây. Thông tin hiện hành và hash nằm trong [metadata video](video_demo.json).
