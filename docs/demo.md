# Trình diễn quy hoạch động trên ảnh

1. Chọn ảnh mẫu. Chỉ E đã chuẩn bị và bộ đếm DP = 0: E là đầu vào; DP chưa chạy.
2. Bấm **Bước tiếp** nhiều lần ở chế độ từng dòng. Quan sát khai báo pixel, best/chosen, kiểm tra mask, biên bắt đầu, best = 0, ghi D rồi ghi parent. Khung mã tô sáng đúng thao tác vừa chạy trong `core.ts`; D chưa hiện trước dòng ghi D, parent chưa hiện trước dòng ghi parent.
3. Chọn **Làm lại**, chạm một pixel giữa ảnh, bấm **Xem DP chọn đường trên ảnh**. Thuật toán tính các pixel trước đó rồi dừng ngay trước pixel đã chọn. Bấm **Bước tiếp** để bắt đầu quyết định tại chính pixel này.
4. Theo từng dòng, đối chiếu tiền nhiệm chưa đọc/đang xét/đã đọc, phép so sánh, best và chosen tạm thời, E hiện tại, D được ghi rồi parent được lưu. Đường vàng là phương án tạm thời cho tới khi ghi parent. D là chi phí cả đường đi, không phải năng lượng riêng của pixel.
5. Bấm **Chạy lượt này**. Quan sát pixel, đường đi, bảng D và mã cùng cập nhật. Tạm dừng rồi tiếp tục; tăng tốc để chạy hết ảnh. Ở chế độ nhanh, khung mã hiển thị thao tác cuối của mỗi nhịp.
6. Khi DP điền xong bảng, quan sát chọn điểm cuối có D nhỏ nhất và truy vết seam. Chỉ tổng năng lượng kết quả; ảnh giữ nguyên kích thước.
7. Đổi hướng ngang hoặc tô mask để chạy lại trên đầu vào mới. Pixel bảo vệ giữ D = ∞; mask phủ hết ảnh làm không có seam khả thi.

Toàn bộ minh họa lấy từ lần chạy thật trên pixel ảnh. Không sử dụng ma trận ví dụ tách rời.

## Thử chu trình thu nhỏ

Trong **Thao tác ảnh**, chọn **Xem một seam** để chạy một lượt mà không xóa. Các thao tác này tự chọn 4096 pixel/nhịp; có thể đổi về từng dòng để quan sát. Chọn **Xóa một seam** hoặc nhập kích thước đích và chọn **Thu nhỏ đến đích**: quan sát DP hoàn tất, seam được giữ lại rồi xóa, kích thước giảm đúng một pixel và bảng D khởi tạo lại trên ảnh mới. Thanh quy trình phản ánh từng giai đoạn. Thử tạm dừng, tiếp tục, hủy; mở lịch sử để đối chiếu từng lượt. Mở bảng so sánh phía dưới, tải PNG hoặc reset ảnh gốc.
