Em xin trình bày quy hoạch động, hay Dynamic Programming, trong Seam Carving, từ định nghĩa trạng thái, thiết lập công thức, đến chứng minh tính đúng và truy vết.

Với seam dọc, mỗi hàng chọn một pixel. Hai pixel liên tiếp chỉ lệch tối đa một cột. Bài toán là tìm đường có tổng năng lượng nhỏ nhất, để khi xóa đường ấy, chiều rộng ảnh giảm một pixel.

Năng lượng được tính trước từ chênh lệch màu giữa các láng giềng ngang và dọc. Project bình phương các chênh lệch trên ba kênh màu, cộng lại rồi lấy căn. Năng lượng cao biểu thị vùng đổi màu mạnh. Đây là đầu vào cho quy hoạch động.

Ta định nghĩa trạng thái đê tại hàng i, cột j là tổng năng lượng nhỏ nhất của một đường hợp lệ từ hàng đầu đến pixel đó. Chú ý: năng lượng đo riêng một pixel; đê đo cả đường đi.

Tại hàng đầu, đường chỉ chứa một pixel, nên đê bằng năng lượng của chính nó. Đây là điều kiện khởi tạo.

Với hàng tiếp theo, đường tới ô hiện tại bắt buộc đi qua một trong ba tiền nhiệm: phía trên bên trái, phía trên cùng cột, hoặc phía trên bên phải. Vì vậy, công thức truy hồi là: đê tại i, j bằng năng lượng tại i, j, cộng giá trị đê nhỏ nhất trong ba tiền nhiệm thuộc hàng i trừ một.

Ở mép ảnh, ta bỏ các tiền nhiệm nằm ngoài ảnh. Thuật toán điền từ trên xuống, trong mỗi hàng từ trái sang phải. Nhờ đó, khi tính một ô, hàng trước đã hoàn tất.

Bây giờ, em áp dụng công thức trên ảnh bốn cột, năm hàng của demo. Chỉ số bắt đầu từ không. Các số em đọc đã làm tròn; chương trình tính bằng số đầy đủ.

Ở hàng không, cột ba, đê bằng năng lượng, khoảng hai trăm bảy mươi chín phẩy hai.

Xuống hàng một, cột ba, hai tiền nhiệm có chi phí khoảng ba trăm hai mươi chín phẩy sáu và hai trăm bảy mươi chín phẩy hai. Chọn số nhỏ hơn, cộng năng lượng hai trăm mười bảy phẩy một năm, ta được khoảng bốn trăm chín mươi sáu phẩy ba.

Đến hàng hai, cột hai, ba chi phí tiền nhiệm là năm trăm tám mươi ba; năm trăm bảy mươi bảy phẩy sáu; và bốn trăm chín mươi sáu phẩy ba. Cộng số nhỏ nhất với năng lượng khoảng hai trăm linh một, ta được sáu trăm chín mươi bảy phẩy ba.

Thuật toán lưu cột ba vào bảng tiền nhiệm, gọi là parent. Trên giao diện, chi phí được ghi trước; bước tiếp theo mới ghi parent.

Vì sao phép chọn này bảo đảm tối ưu? Giả sử hàng trước đã chứa chi phí tối ưu. Nếu phần đường tới tiền nhiệm còn có thể rẻ hơn, thay phần ấy sẽ làm cả đường tới ô hiện tại rẻ hơn. Vì thế, đường tối ưu phải chứa phần đường tối ưu. Đó là cấu trúc con tối ưu. Khởi tạo đúng, rồi áp dụng lập luận này từng hàng, ta có cả bảng đúng.

Các ô kế tiếp cũng dùng lại những kết quả của hàng trước. Đây là các bài toán con gối nhau. Vét cạn có thể phải xét số đường tăng theo hàm mũ; quy hoạch động chỉ tính mỗi ô một lần, xét tối đa ba tiền nhiệm. Thời gian và bộ nhớ bảng tỷ lệ với chiều rộng nhân chiều cao.

Khi điền xong, ô nhỏ nhất ở hàng cuối nằm tại cột một. Ta truy vết ngược theo parent: cột một, rồi hai, hai, ba, ba. Đọc từ trên xuống, seam là ba, ba, hai, hai, một. Đường vàng có tổng năng lượng khoảng một nghìn hai trăm năm mươi lăm phẩy ba.

Xóa seam làm ảnh từ bốn cột còn ba. Các láng giềng thay đổi, nên phải tính lại năng lượng và chạy lại quy hoạch động trước lần xóa tiếp theo.

Pixel được tô bảo vệ có chi phí vô cực và bị loại khỏi đường đi. Nếu hàng cuối không có chi phí hữu hạn, ứng dụng báo không có seam hợp lệ.

Kết quả được bảo đảm là seam tối ưu trên ảnh hiện tại, chưa phải toàn bộ chuỗi xóa tối ưu. Em xin cảm ơn và sẵn sàng trả lời câu hỏi.
