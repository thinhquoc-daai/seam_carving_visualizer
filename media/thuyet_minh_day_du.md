Em chào cô. Đề tài của em là trực quan hóa quy hoạch động, hay Dynamic Programming, trong Seam Carving. Co ảnh không đều có thể làm méo hình; cắt ảnh có thể mất nội dung. Seam Carving tìm và xóa đường điểm ảnh có tổng năng lượng thấp. Demo cho thấy cách chọn đường.

Em chọn bài toán này vì nhìn thấy được quyết định DP trên ảnh và bảng số. Em sẽ chạy demo, giải thích thuật toán và quá trình xây dựng.

Em dùng Codex với GPT sáu chấm một Sol và GPT sáu Astra để hỗ trợ mã, kiểm thử và tài liệu. Demo dùng React, TypeScript, Vite, Canvas và Web Worker. Em luôn preview sau triển khai rồi phản hồi; trợ lý thực hiện kiểm thử tự động.

Em bấm Chọn từ máy, mở ảnh ví dụ số năm, bốn cột, năm hàng, rồi chọn DP dọc. Chỉ số bắt đầu từ không. Demo cũng nhận PNG, JPEG hoặc ảnh mẫu.

Em chọn Xem pixel, bấm cột hai, hàng hai; cửa sổ RGB hiện màu tại đó. Bản đầu dùng lưới riêng, chưa giải thích pixel nào trên ảnh đang được xử lý. Em yêu cầu ảnh, màu và đường đi dùng chung dữ liệu. AI chuyển phần quan sát sang ảnh hiện tại. Em thử lại vị trí; QA đối chiếu RGB, tọa độ khi zoom. Cửa sổ nhỏ giới hạn phần quan sát, DP vẫn chạy toàn ảnh.

Seam dọc đi từ trên xuống dưới, mỗi hàng đúng một pixel, hai hàng liên tiếp lệch tối đa một cột. Ta cần tổng chi phí nhỏ nhất. Chọn pixel rẻ nhất từng hàng có thể không tạo được đường hợp lệ.

Em dùng lớp Energy để xem bản đồ năng lượng, hay energy map. Chương trình lấy chênh lệch màu giữa hai láng giềng ngang và hai láng giềng dọc, bình phương trên các kênh đỏ, lục, lam, cộng rồi lấy căn. Alpha không tham gia. Năng lượng cao phản ánh thay đổi màu, chưa xác định ý nghĩa vật thể.

Láng giềng ở biên quấn vòng khi tính năng lượng; seam không quấn vòng. Bộ đếm năng lượng đã đủ hai mươi pixel, DP chưa xử lý ô nào. Đây là đầu vào của DP.

Em chọn Từng dòng lệnh rồi bấm Bước tiếp. Khung mã sáng theo thao tác vừa chạy. Bảng chi phí tích lũy, hay cumulative cost, ký hiệu đê, lưu tổng năng lượng nhỏ nhất của đường hợp lệ từ hàng đầu đến ô đang xét. Năng lượng tính riêng một pixel; đê tính cả đoạn đường. Ảnh, mask, năng lượng, đê và parent được lưu trong các mảng.

Ở hàng đầu, đê bằng năng lượng vì đường chỉ có một pixel. Ở hàng sau, mỗi ô xét tối đa ba tiền nhiệm: chéo trái, thẳng trên và chéo phải. Công thức là năng lượng hiện tại cộng đê nhỏ nhất trong những tiền nhiệm hợp lệ.

Ở cột đầu, ta bỏ tiền nhiệm bên trái; cột cuối bỏ phía phải. Chương trình điền từ trái sang phải, trên xuống dưới. Khi tính một ô, hàng trước đã có kết quả để đọc.

Em tiếp tục Bước tiếp đến ô đầu hàng một. Hai tiền nhiệm có chi phí khoảng ba trăm chín mươi sáu phẩy chín và ba trăm tám mươi bốn. Chọn số nhỏ hơn, cộng năng lượng hai trăm chín mươi tám phẩy sáu, ta được sáu trăm tám mươi hai phẩy sáu. Em đọc số làm tròn; chương trình tính bằng giá trị đầy đủ.

Em bấm Làm lại, dùng Xem pixel chọn cột hai, hàng hai, rồi bấm Xem DP chọn đường trên ảnh. Chương trình tính mười pixel trước đó, dừng ngay trước ô này. Em bấm Bước tiếp để theo dõi quyết định.

Tiền nhiệm trái có chi phí khoảng năm trăm tám mươi ba. Tiền nhiệm giữa, năm trăm bảy mươi bảy phẩy sáu, nhỏ hơn nên được chọn thay. Tiền nhiệm phải, bốn trăm chín mươi sáu phẩy ba, lại nhỏ hơn. Lựa chọn là cột ba, hàng một. Ta so sánh chi phí cả đường đến tiền nhiệm.

Đến dòng ghi đê, cộng năng lượng khoảng hai trăm linh một, ta được sáu trăm chín mươi bảy phẩy ba.

Parent vẫn chưa ghi.

Em bấm thêm một bước: parent mới lưu tiền nhiệm cột ba, hàng một để dựng lại đường sau này.

Đường vàng mới đến ô đang xét, chưa phải seam cuối.

Nếu chi phí hòa, chương trình giữ lựa chọn bên trái nhất.

Bản trước từng hiện biến quá sớm, gộp ghi đê với parent. Em yêu cầu mã, biến và bảng phản ánh thao tác vừa chạy. AI thêm điểm dừng trong lõi, sửa thời điểm hiện dữ liệu. Em preview từng bước; kiểm thử đối chiếu thứ tự. Kết quả vừa thấy là đê được ghi trước parent.

Vì sao đây là quy hoạch động? Nhiều ô dùng lại kết quả hàng trước: các bài toán con gối nhau. Nếu đường đến tiền nhiệm chưa tối ưu, thay bằng đường rẻ hơn cùng tới đó sẽ giảm tổng chi phí. Đó là cấu trúc con tối ưu. Vì vậy, ta chỉ cần lưu lời giải tốt nhất đến mỗi ô.

Số đường vét cạn có thể tăng theo hàm mũ. Lõi DP tính mỗi ô một lần, xét tối đa ba tiền nhiệm. Thời gian và bộ nhớ tỷ lệ với số pixel. Phần vẽ trên giao diện có chi phí riêng.

Em bấm Chạy lượt này, thử Tạm dừng lượt này, rồi chạy tiếp ở mức nhanh. Trạng thái vẫn tiếp tục; chỉ thao tác cuối mỗi nhịp được hiển thị.

Khi bảng đã điền xong, chi phí nhỏ nhất ở hàng cuối thuộc cột một: khoảng một nghìn hai trăm năm mươi lăm phẩy ba.

Truy vết ngược, hay backtracking, đọc parent qua các cột hai, hai, ba, ba.

Từ trên xuống, seam đi qua cột ba, ba, hai, hai, một.

Chi phí tới mỗi ô đã tối ưu, điểm cuối lại nhỏ nhất, nên đường này tối ưu trên ảnh hiện tại.

Em bấm Xóa một seam. Ảnh bốn cột còn ba cột, chiều cao giữ nguyên; vùng bảo vệ, hay mask, cũng cập nhật. Láng giềng đổi nên phải tính lại năng lượng và DP. Trước khi dùng ảnh thật, em thử thêm hướng ngang và mask.

Em bấm Reset ảnh gốc: xóa mask và lịch sử, rồi chọn DP ngang và Xem một seam. Mỗi cột lấy một pixel; xóa làm giảm chiều cao. Lõi đổi vai trò hàng, cột, nhưng hiển thị tọa độ ảnh.

Đây là thao tác tạo và xóa vùng bảo vệ trực tiếp trên ảnh, không dùng nút đặt mask sẵn. Em nạp ảnh bốn cột, năm hàng, chọn hướng dọc và đặt cỡ cọ một pixel. Màu hồng sẽ cho biết vùng đang được bảo vệ.

Em bấm Cọ vẽ, giữ chuột và kéo qua hai pixel ở cột một và cột hai của hàng hai. Khi thả chuột, vùng màu hồng được lưu vào mask. Hai pixel này đã được bảo vệ; dữ liệu màu của ảnh vẫn giữ nguyên.

Em bấm Xem một seam. Quy hoạch động chạy lại với vùng vừa tô bằng cọ. Đường vàng đi qua cột không ở hàng hai và tránh cả hai pixel màu hồng. Ảnh vẫn có bốn cột, năm hàng; xem seam chưa xóa điểm ảnh.

Bây giờ em bấm Tẩy và kéo trên pixel ở cột hai, hàng hai. Màu hồng tại pixel đó biến mất vì mask đã được gỡ. Pixel ở cột một vẫn được bảo vệ. Tẩy chỉ gỡ vùng bảo vệ nơi con trỏ đi qua, không xóa pixel và không sửa màu ảnh.

Em bấm Xem một seam lần nữa. Pixel ở cột hai, hàng hai đã được mở lại, nên seam đi qua pixel này như đường ban đầu. Tổng chi phí trở về khoảng một nghìn hai trăm năm mươi lăm phẩy ba. Phần bảo vệ còn lại ở cột một vẫn được tôn trọng.

Cuối cùng, em bấm Xóa mask để gỡ toàn bộ vùng bảo vệ còn lại. Tẩy dùng khi chỉ muốn sửa một phần vùng đã tô; Xóa mask dùng khi muốn bỏ tất cả. Trong cả hai thao tác, ảnh nguồn vẫn giữ nguyên màu và kích thước.

Cọ từng làm vùng DP cập nhật liên tục. AI tách nét đang vẽ, kết thúc nét mới tạo phiên tính; giữ chiều cao khung thông tin ổn định. Em thử lại, đối chiếu với QA.

Em mở ví dụ bảo vệ điểm ảnh để đối chiếu cùng một ảnh trước và sau khi đặt mask. Ảnh ví dụ có bốn cột, năm hàng. Trước hết, em chạy khi chưa bảo vệ. Seam từ trên xuống đi qua các cột ba, ba, hai, hai, một; tổng năng lượng khoảng một nghìn hai trăm năm mươi lăm phẩy ba. Đường này đi qua pixel ở cột hai, hàng hai.

Bây giờ em bảo vệ đúng pixel ở cột hai, hàng hai và chạy lại. Màu nguồn của ảnh vẫn giữ nguyên, chỉ mask thay đổi. Đường seam mới đi qua các cột hai, một, không, không, một và tránh pixel đã bảo vệ. Tổng chi phí tăng lên khoảng một nghìn ba trăm linh năm phẩy hai. Đây là seam tối ưu trong những đường còn hợp lệ sau khi thêm ràng buộc.

Trong bảng quy hoạch động, ô được bảo vệ có chi phí đê bằng vô cùng. Năng lượng riêng của pixel vẫn khoảng hai trăm linh một. Như vậy, mask không sửa màu nguồn và không làm năng lượng biến mất; nó loại pixel này khỏi đường đi. Các ô phía sau chỉ xét những tiền nhiệm có đường hợp lệ.

Em chọn xóa seam có bảo vệ. Chiều rộng giảm từ bốn xuống ba, chiều cao vẫn là năm. Pixel được bảo vệ không bị xóa; nó chuyển từ cột hai sang cột một, vẫn ở hàng hai, vì một pixel bên trái đã bị loại. Chương trình đối chiếu dữ liệu màu và mask thật của ảnh mới với ảnh nguồn. Thông báo xác nhận cho thấy màu đỏ hai mươi ba, lục bốn mươi ba, lam hai mươi và alpha hai trăm năm mươi lăm được giữ nguyên.

Tiếp theo, em bảo vệ cả hàng hai. Mọi seam dọc từ trên xuống dưới đều phải đi qua hàng này, nên không còn đường hợp lệ. Chương trình báo không có seam và giữ ảnh bốn nhân năm. Nó không bỏ qua vùng bảo vệ để cố thu nhỏ ảnh.

Bảng đê cho thấy toàn bộ hàng được bảo vệ và các ô không còn đường đi phía sau đều mang giá trị vô cùng. Khi dùng ảnh riêng, người dùng có thể tô bằng cọ, xóa bằng tẩy rồi chạy lại. Tắt lớp hiển thị mask chỉ ẩn màu phủ, không gỡ bảo vệ. Các hình trong đoạn này là checkpoint thật, được giữ trên màn hình để đối chiếu từng kết quả.

Em bấm Chọn từ máy, mở ảnh thử số một: người trên mũi thuyền, phía sau là nước và vách núi. Ảnh được chuẩn bị về sáu trăm bốn mươi nhân bốn trăm hai mươi sáu. Năng lượng sẵn sàng, DP chưa điền.

Em bấm Xem một seam. Đường đầu nằm gần mép phải, tổng khoảng bốn nghìn sáu trăm bốn mươi ba phẩy bốn. Mỗi hàng một pixel, tức bốn trăm hai mươi sáu pixel. Xóa một seam đưa chiều rộng xuống sáu trăm ba mươi chín.

Em đặt rộng đích năm trăm mười hai, bấm Thu nhỏ đến đích, thử Tạm dừng rồi Tiếp tục. Chiều cao giữ nguyên. Đợt này xóa một trăm hai mươi bảy seam; cộng seam trước là một trăm hai mươi tám. Mỗi lượt tính năng lượng, DP và truy vết trên ảnh mới. Hủy giữ ảnh đã xử lý.

Bản đầu chưa thể hiện rõ việc chạy lại. Em yêu cầu hiện từng chu trình cùng kích thước. AI sửa luồng và lịch sử; em preview giảm liên tiếp. Em mở Lịch sử xóa seam, rồi Tải PNG. Sau đổi bố cục, chức năng từng thiếu; em yêu cầu khôi phục và thử lại.

Em mở bảng so sánh. Co ảnh nén đều cả người và thuyền; cắt giữa giữ tỷ lệ nhưng bỏ hai mép. Ở bản Seam Carving, người và thuyền không bị nén đều như vậy, còn nền đã đổi hình dạng. Đây là quan sát trên ảnh này, chưa phải đánh giá chất lượng định lượng.

Bộ thử nghiệm trước có hai mươi sáu đầu vào: ca thường, biên, lớn, mask, dữ liệu sai. Ca nhỏ đối chiếu vét cạn Python; ca lớn dùng cài đặt riêng. Hồ sơ sáu tháng mười ghi chín mươi bảy phép kiểm tra dữ liệu, ba mươi bảy kiểm thử đơn vị, ba mươi ba ca giao diện đạt. Ảnh thật vừa dùng là ca bổ sung.

DP tối ưu một seam hiện tại, chưa bảo đảm chuỗi xóa tối ưu. Một ảnh thật cũng chưa đủ đánh giá chất lượng trên mọi ảnh. Nên thử thêm nhiều dạng ảnh và đánh giá người xem có hiểu quyết định không. Sau đây em xin kết thúc phần trình bày, em cảm ơn cô đã lắng nghe và hỗ trợ.
