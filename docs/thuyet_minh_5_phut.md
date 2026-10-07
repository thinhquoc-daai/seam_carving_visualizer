Em xin trình bày đề tài trực quan hóa quy hoạch động, hay Dynamic Programming, trong Seam Carving. Câu hỏi đặt ra là: khi thu nhỏ ảnh, làm sao chọn những pixel cần xóa dựa trên nội dung ảnh?

Seam Carving tìm một đường pixel liên thông gọi là seam. Với seam dọc, mỗi hàng có đúng một pixel được chọn. Sang hàng tiếp theo, đường đi chỉ được giữ nguyên cột hoặc lệch một cột sang trái, sang phải. Xóa đường này sẽ làm ảnh hẹp đi một pixel.

Nhưng trong rất nhiều đường như vậy, chọn đường nào? Đây là nhiệm vụ của quy hoạch động.

Trước hết, mỗi pixel được gán một mức năng lượng. Project tính mức này từ chênh lệch màu đỏ, xanh lá và xanh dương giữa các láng giềng ngang, dọc: bình phương các chênh lệch, cộng lại rồi lấy căn. Vùng đổi màu mạnh thường có năng lượng cao. Bản đồ năng lượng giúp quan sát những giá trị ấy.

Ta có thể hình dung năng lượng là chi phí đi qua một pixel. Mục tiêu là tìm đường từ trên xuống dưới có tổng chi phí nhỏ nhất.

Điểm mấu chốt nằm ở chữ “tổng”. Chọn pixel rẻ nhất ngay trước mắt chưa chắc tạo ra đường rẻ nhất. Ta cần biết cả chi phí đã đi để tới được pixel đó.

Vì vậy, thuật toán lập bảng chi phí tích lũy, ký hiệu là D. Mỗi ô trả lời một câu hỏi: từ hàng đầu đến pixel này, đường hợp lệ rẻ nhất tốn bao nhiêu?

Ở hàng đầu, đường đi chỉ gồm một pixel, nên chi phí tích lũy bằng năng lượng của chính pixel ấy.

Từ hàng thứ hai, muốn đến một ô, ta phải đi qua một trong ba ô phía trên: chéo trái, thẳng trên hoặc chéo phải. Ta chọn chi phí tích lũy nhỏ nhất trong ba ô đó, rồi cộng năng lượng của ô hiện tại. Tại mép ảnh, chỉ xét những ô còn nằm trong ảnh.

Bảng được điền từng hàng từ trên xuống. Trong mỗi hàng, thuật toán đi từ trái sang phải. Như vậy, khi tính một ô, các kết quả cần dùng ở hàng trước đã sẵn sàng.

Ở ảnh ví dụ bốn cột, năm hàng, xét pixel cột hai, hàng hai, với chỉ số bắt đầu từ không. Ba chi phí phía trên khoảng năm trăm tám mươi ba; năm trăm bảy mươi bảy phẩy sáu; và bốn trăm chín mươi sáu phẩy ba.

Thuật toán chọn số cuối, cộng năng lượng hiện tại khoảng hai trăm linh một. Kết quả là sáu trăm chín mươi bảy phẩy ba.

Trên giao diện, ta thấy lần lượt việc đọc, so sánh, ghi chi phí, rồi lưu tiền nhiệm. Tiền nhiệm cho biết đường tốt nhất vừa đi từ ô nào tới đây.

Vì sao cách này đúng? Nếu phần đường trước đó còn có thể rẻ hơn, thay nó bằng phần rẻ hơn sẽ giảm cả tổng đường đi. Vì vậy, đường tối ưu phải chứa phần đường tối ưu. Các ô cũng dùng lại kết quả của hàng trước. Đó là cấu trúc con tối ưu và các bài toán con gối nhau.

Khi bảng hoàn tất, thuật toán chọn ô có chi phí nhỏ nhất ở hàng cuối. Sau đó, lần ngược các tiền nhiệm đã lưu để khôi phục seam màu vàng. Mỗi ô chỉ xét tối đa ba tiền nhiệm, nên thời gian điền bảng tỷ lệ với số pixel.

Bây giờ, xóa seam làm ảnh từ bốn cột còn ba. Các láng giềng đã thay đổi, nên năng lượng phải tính lại và quy hoạch động chạy lại trước lần xóa tiếp theo.

Người dùng còn có thể tô vùng bảo vệ để cấm seam đi qua. Nếu mọi đường bị chặn, ứng dụng báo không có seam hợp lệ. Tuy nhiên, năng lượng màu không hiểu ý nghĩa vật thể. Thuật toán chỉ bảo đảm seam tối ưu trên ảnh hiện tại; cả chuỗi xóa chưa chắc tối ưu toàn cục.

Giá trị của demo là làm rõ từng quyết định ấy: từ pixel, qua bảng chi phí, đến đường bị xóa. Hướng phát triển tiếp theo là đánh giá mức dễ hiểu của phần trực quan. Em xin cảm ơn và sẵn sàng trao đổi thêm.
