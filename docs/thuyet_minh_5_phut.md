Em xin trình bày cách quy hoạch động, hay Dynamic Programming, hoạt động trong Seam Carving.

Ở đây, seam dọc là đường nối từ trên xuống dưới, mỗi hàng chứa đúng một pixel. Hai pixel liên tiếp lệch tối đa một cột. Xóa một seam sẽ giảm chiều rộng ảnh một pixel. Nhiệm vụ của quy hoạch động là tìm seam có tổng năng lượng nhỏ nhất.

Em dùng ảnh ví dụ bốn cột, năm hàng, chọn hướng dọc và chưa tô vùng bảo vệ.

Khi ảnh được mở, chương trình tính năng lượng từ chênh lệch màu của các láng giềng ngang và dọc: bình phương chênh lệch trên ba kênh màu, cộng rồi lấy căn. Bản đồ năng lượng thể hiện kết quả này. Bộ đếm năng lượng đã đủ hai mươi pixel, còn bộ đếm quy hoạch động vẫn bằng không.

Từ đầu vào ấy, quy hoạch động bắt đầu tìm đường.

Bảng đê lưu chi phí tích lũy. Tại hàng i, cột j, giá trị đê trả lời câu hỏi: đường hợp lệ rẻ nhất từ hàng đầu đến pixel này có tổng năng lượng bao nhiêu? Năng lượng riêng của pixel chỉ là một phần trong tổng ấy.

Đầu tiên, thuật toán điền toàn bộ hàng không. Mỗi đường ở đây chỉ chứa một pixel, nên đê bằng năng lượng của chính pixel đó.

Từ hàng một, mỗi ô có tối đa ba tiền nhiệm ở hàng trên: chéo trái, cùng cột và chéo phải. Công thức là: chi phí tích lũy hiện tại bằng năng lượng hiện tại, cộng chi phí tích lũy nhỏ nhất trong các tiền nhiệm hợp lệ. Ở mép ảnh, bỏ những vị trí ngoài ảnh.

Thuật toán đi từ trái sang phải, hết hàng mới xuống hàng tiếp theo. Vì vậy, mọi tiền nhiệm cần đọc đều đã được tính. Trên giao diện, bảng đê được điền dần theo đúng thứ tự này. Thuật toán chưa chọn một seam hoàn chỉnh để đi theo.

Em làm lại lượt tính và chọn pixel cột hai, hàng hai, tính từ số không. Nút quan sát cho tính mười pixel trước đó rồi dừng ngay trước ô này.

Ba tiền nhiệm có chi phí khoảng năm trăm tám mươi ba; năm trăm bảy mươi bảy phẩy sáu; và bốn trăm chín mươi sáu phẩy ba. Chương trình lần lượt đọc, so sánh và cập nhật lựa chọn tốt nhất. Cộng số nhỏ nhất với năng lượng hiện tại khoảng hai trăm linh một, ta được sáu trăm chín mươi bảy phẩy ba. Các số vừa đọc đã làm tròn.

Khung mã tô sáng thao tác vừa thực hiện. Đê được ghi trước. Bước tiếp theo mới lưu tiền nhiệm vào parent, ở đây là cột ba của hàng một. Đường vàng lúc này mới đi tới pixel đang xét, chưa phải seam tối ưu toàn ảnh.

Vì sao chỉ giữ chi phí tốt nhất là đủ? Nếu phần đường tới tiền nhiệm còn có thể rẻ hơn, thay phần ấy sẽ giảm cả đường tới ô hiện tại. Đó là cấu trúc con tối ưu. Hàng đầu đúng; áp dụng công thức trên từng hàng thì cả bảng đúng.

Nhiều ô cùng dùng lại kết quả ở hàng trước, thể hiện các bài toán con gối nhau. Mỗi ô chỉ xét tối đa ba tiền nhiệm. Thời gian điền bảng của lõi và bộ nhớ tỷ lệ với số pixel, trong khi vét cạn có thể gặp số đường tăng theo hàm mũ.

Khi cả bảng hoàn tất, thuật toán mới chọn ô nhỏ nhất ở hàng cuối, tại cột một. Từ đó, truy ngược parent qua các cột hai, hai, ba, ba. Đọc từ trên xuống, seam là ba, ba, hai, hai, một. Kết quả của quy hoạch động là đường seam này. Ảnh vẫn bốn cột, năm hàng.

Khi xóa seam, ảnh còn ba cột. Pixel và vùng bảo vệ được cập nhật cùng nhau. Láng giềng thay đổi nên năng lượng phải tính lại; bảng đê cũng bắt đầu lượt mới.

Thu nhỏ đến đích sẽ lặp: tính năng lượng, điền bảng, chọn điểm cuối, truy vết, rồi xóa. Nếu vùng bảo vệ chặn mọi đường, chương trình báo không có seam hợp lệ.

Quy hoạch động bảo đảm seam tối ưu trên ảnh hiện tại, chưa bảo đảm toàn bộ chuỗi xóa tối ưu. Em xin kết thúc phần trình bày, cảm ơn cô đã lắng nghe.
