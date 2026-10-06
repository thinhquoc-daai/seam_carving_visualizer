# Phụ lục: Prompt và phản hồi định hướng phát triển

Phụ lục ghi prompt khởi tạo đầy đủ và các prompt tiêu biểu trong lịch sử trao đổi. Nội dung trong khối `text` được chép từ yêu cầu của sinh viên, giữ cách diễn đạt gốc. Các câu lặp được gộp, không gán thời điểm gửi cho từng câu. Các dòng **Vai trò trong phát triển** là phần diễn giải của báo cáo.

Phụ lục không phải bản xuất toàn bộ hội thoại và không chứa toàn bộ câu trả lời của AI. Việc đối chiếu kết quả được thực hiện qua mã nguồn, kiểm thử và `docs/verification.md`.

## P00 — Yêu cầu khởi tạo đầy đủ

**Nguồn:** Văn bản yêu cầu ban đầu do sinh viên cung cấp trong tệp đính kèm.

```text
Bạn là kỹ sư phần mềm phụ trách hoàn thiện một đồ án môn Phân tích và Thiết kế thuật toán (CS112).

Hãy trực tiếp xây dựng, chạy, kiểm thử và hoàn thiện ứng dụng dưới đây trong workspace hiện tại. Tôi cần sản phẩm hoạt động và tài liệu đủ để hiểu, trình diễn và bảo vệ thuật toán.

TÊN ĐỀ TÀI
“Trực quan hóa tương tác thuật toán Seam Carving với vùng bảo vệ do người dùng lựa chọn”.

1. MỤC TIÊU

Xây dựng ứng dụng web giúp người dùng:
- Thu nhỏ ảnh theo nội dung bằng thuật toán Seam Carving.
- Quan sát cách tính năng lượng pixel, xây dựng bảng quy hoạch động, truy vết và xóa seam.
- Tô vùng bảo vệ để tác động vào lựa chọn của thuật toán.
- So sánh kết quả với co ảnh và cắt ảnh thông thường.
- Hiểu lý do thuật toán chọn một seam cụ thể.

Đối tượng sử dụng là sinh viên và giảng viên. Giao diện, hướng dẫn và giải thích bằng tiếng Việt.

Điểm nhấn của sản phẩm là quan hệ giữa đầu vào, quyết định thuật toán và kết quả hình ảnh.

2. CÁCH LÀM VIỆC VÀ PHẠM VI TỰ CHỦ

- Kiểm tra workspace và hướng dẫn áp dụng trước khi sửa file.
- Nếu có ứng dụng phù hợp, phát triển theo cấu trúc và công nghệ hiện có.
- Nếu workspace chỉ có tài liệu học tập hoặc chưa có ứng dụng, tạo dự án trong thư mục seam_carving_visualizer; giữ nguyên tài liệu hiện có.
- Mặc định dùng React, TypeScript, Vite và HTML Canvas. Chọn công cụ CSS phù hợp, hạn chế dependency.
- Xử lý ảnh hoàn toàn trong trình duyệt; không cần backend, tài khoản hay API trả phí.
- Bạn được tự tạo/sửa file thuộc dự án, cài dependency cần thiết, chạy ứng dụng và các kiểm tra liên quan trong giới hạn quyền môi trường.
- Tự quyết định các chi tiết kỹ thuật và thiết kế chưa được quy định. Ghi ngắn các giả định đáng chú ý.
- Chỉ hỏi khi có thiếu sót thực sự ngăn cản triển khai. Những lựa chọn thông thường về layout, màu sắc, thư viện và tên component do bạn tự giải quyết.
- Lập kế hoạch ngắn rồi triển khai ngay. Tiếp tục sửa lỗi đến khi đạt tiêu chí hoàn thành; không kết thúc ở kế hoạch hoặc scaffold.
- Nếu công cụ không cho phép thực hiện một bước, hoàn thiện các phần độc lập còn lại và báo rõ bước chưa xác minh.
- Phạm vi hoàn thành là ứng dụng chạy local. Không tự triển khai công khai hoặc dùng dịch vụ trả phí.

3. CHỨC NĂNG BẮT BUỘC

A. Đầu vào ảnh
- Upload hoặc kéo thả PNG/JPEG.
- Có ít nhất ba ảnh mẫu lưu trong dự án, dùng được ngay và có nguồn sử dụng hợp lệ; có thể tự tạo ảnh mẫu.
- Hiển thị kích thước ảnh gốc và ảnh đang xử lý.
- Kiểm tra file lỗi, loại file không hỗ trợ và giới hạn kích thước.
- Có thể giới hạn ảnh làm việc ở cạnh dài tối đa 640 pixel để giữ tương tác mượt. Nếu giảm độ phân giải, thông báo rõ và dùng cùng ảnh làm việc cho mọi phép so sánh.

B. Thu nhỏ ảnh
- Chọn chiều ngang hoặc chiều dọc và kích thước đích.
- Xem trước seam tiếp theo trước khi xóa.
- Xóa một seam, chạy tự động, tạm dừng, điều chỉnh tốc độ và reset.
- Có tiến độ và khả năng hủy quá trình đang chạy.
- Tải ảnh kết quả dưới dạng PNG.
- Kiểm tra kích thước đích hợp lệ và không xóa chiều ảnh xuống dưới một pixel.

C. Vùng bảo vệ
- Dùng cọ để tô vùng cần giữ, có điều chỉnh kích thước cọ, tẩy và xóa toàn bộ mask.
- Hiển thị mask bán trong suốt trên ảnh.
- Bảo vệ cứng: seam không được đi qua pixel đã đánh dấu.
- Nếu không tồn tại seam hợp lệ, dừng và giải thích rõ để người dùng sửa mask hoặc kích thước đích.
- Mask phải được cập nhật cùng ảnh sau mỗi lần xóa seam, kể cả khi xử lý chiều ngang.
- Tọa độ cọ phải chính xác khi canvas được scale theo layout.
- Chỉ cho chỉnh mask khi thuật toán đang ở trạng thái an toàn; thay đổi mask phải vô hiệu hóa kết quả tính toán cũ.

D. Trực quan hóa
- Bật/tắt ảnh, bản đồ năng lượng, vùng bảo vệ và seam được chọn.
- Hiển thị năng lượng tổng của seam, kích thước hiện tại và số seam đã xóa.
- Có giải thích ngắn cho từng giai đoạn đang thực hiện.
- Làm nổi bật dòng mã giả tương ứng với bước đang quan sát.
- Mọi giá trị và đường seam hiển thị phải lấy từ thuật toán thực.

E. Chế độ học thuật toán
- Có một lưới năng lượng nhỏ, ví dụ 8 × 6, để người học quan sát từng bước.
- Người dùng sửa giá trị năng lượng không âm và đánh dấu ô bảo vệ.
- Các bước bao gồm khởi tạo, tính từng ô DP, chọn điểm kết thúc và truy vết.
- Khi tính một ô, hiển thị các ô tiền nhiệm hợp lệ, giá trị của chúng và ô được chọn.
- Có bước tiếp theo, chạy tự động, tạm dừng và reset.
- Dùng chung lõi thuật toán với chế độ xử lý ảnh; không viết một mô phỏng có logic khác.
- Quy định rõ phá hòa để cùng đầu vào luôn có cùng kết quả.

F. So sánh
- Hiển thị ảnh đầu vào, Seam Carving, co ảnh thông thường và cắt ảnh ở cùng kích thước đích.
- Ghi rõ quy tắc cắt ảnh.
- Có ít nhất một ví dụ thể hiện ưu điểm của Seam Carving và một ví dụ dễ gây biến dạng.
- Giải thích giới hạn theo đặc điểm ảnh, không khẳng định Seam Carving luôn tốt hơn.

4. THUẬT TOÁN VÀ TÍNH ĐÚNG ĐẮN

Tự cài đặt lõi Seam Carving bằng TypeScript, không dùng thư viện giải sẵn seam.

Tách lõi thành các hàm có thể kiểm thử độc lập:
- Tính năng lượng.
- Tìm seam dọc tối ưu.
- Xóa seam và cập nhật mask.
- Xử lý seam ngang bằng chuyển vị hoặc cách tương đương đúng đắn.
- Sinh sự kiện phục vụ trực quan hóa khi cần.

Chọn hàm năng lượng dựa trên gradient màu RGB; nêu công thức và quy tắc xử lý biên trong tài liệu.

Với seam dọc:
D[0, x] = E[0, x]

D[y, x] = E[y, x] + min(
  D[y-1, x-1],
  D[y-1, x],
  D[y-1, x+1]
)

Chỉ xét các tiền nhiệm nằm trong ảnh. Pixel bảo vệ là trạng thái không thể đi qua.

Lưu tiền nhiệm để truy vết từ ô có chi phí nhỏ nhất ở hàng cuối. Xử lý đúng trường hợp toàn bộ đường đi đều bất khả thi, không để Infinity hoặc NaN làm hỏng UI.

Sau mỗi lần xóa seam:
- Cập nhật dữ liệu pixel và mask.
- Tính lại năng lượng cần thiết cho ảnh mới.
- Tìm seam trên trạng thái ảnh hiện tại.

Giải thích tính đúng đắn bằng cấu trúc tối ưu và lập luận theo từng hàng.

Phân tích:
- Chi phí tính năng lượng.
- Thời gian và bộ nhớ để tìm, truy vết và xóa một seam.
- Chi phí xóa nhiều seam khi kích thước ảnh thay đổi.
- Chi phí lưu trace phục vụ trực quan hóa.

Phân biệt rõ:
“Seam có năng lượng nhỏ nhất trên ảnh hiện tại”
với
“Toàn bộ chuỗi lần xóa tạo ra kết quả tối ưu toàn cục”.

Không khẳng định thuật toán cơ bản bảo đảm điều thứ hai.

5. UI VÀ KHẢ NĂNG SỬ DỤNG

Thiết kế một ứng dụng hoàn chỉnh, dễ trình diễn:
- Khu vực ảnh là trọng tâm.
- Các điều khiển nhóm theo nhập ảnh, bảo vệ, chạy và quan sát.
- Có trạng thái rỗng, đang xử lý, lỗi, hoàn tất và không có seam hợp lệ.
- Nút phải được bật/tắt đúng trạng thái.
- Có chú giải màu và hướng dẫn bắt đầu ngắn.
- Không chỉ dùng màu để truyền đạt trạng thái.
- Giao diện dùng tốt trên màn hình laptop; bố cục vẫn sử dụng được trên màn hình nhỏ.
- Animation giúp giải thích bước thuật toán, không che khuất dữ liệu.

Với ảnh lớn, không animation từng pixel. Dùng chế độ lưới nhỏ để giải thích chi tiết và chế độ ảnh để quan sát từng seam.

Tránh khóa main thread trong một vòng lặp dài. Dùng Web Worker hoặc chia công việc thành các lượt có thể hủy. Giới hạn bộ nhớ trace và xử lý đúng kết quả bất đồng bộ đã lỗi thời sau reset hoặc đổi ảnh.

6. KIỂM THỬ VÀ XÁC MINH

Viết các kiểm thử có ý nghĩa cho lõi thuật toán:
- Trên lưới nhỏ, đối chiếu năng lượng seam DP với vét cạn độc lập.
- Seam có đúng số phần tử, nằm trong miền và hai vị trí liên tiếp lệch không quá một cột.
- Phá hòa cho kết quả xác định.
- Xóa seam tạo đúng kích thước và dữ liệu pixel.
- Xử lý đúng ảnh một hàng, một cột, năng lượng đồng đều và mask chặn mọi đường.
- Mask và ảnh vẫn khớp sau nhiều lần xóa seam.
- Xử lý seam ngang đúng.
- Pixel được bảo vệ không bị xóa.

Kiểm tra luồng UI:
- Upload → tô mask → xem seam → chạy từng bước → chạy tự động → tạm dừng → reset → xuất PNG.
- Chế độ lưới thể hiện đúng giá trị DP và truy vết.
- Đổi ảnh/reset trong khi chạy không khiến kết quả cũ ghi đè.
- Không có lỗi console trong luồng chính.

Chạy typecheck, test và production build phù hợp với dự án.
Nếu có công cụ trình duyệt, mở ứng dụng, thử các tương tác chính và kiểm tra trực quan. Sửa vấn đề phát hiện được.

Báo chính xác kiểm tra nào đã chạy, kết quả và phần nào chưa xác minh. Không tạo số liệu benchmark hoặc bằng chứng kiểm thử giả.

7. TÀI LIỆU BÀN GIAO

Tạo các tài liệu tiếng Việt trong dự án:
- README.md: cài đặt, lệnh chạy, chức năng và hướng dẫn sử dụng.
- docs/algorithm.md: mô hình bài toán, công thức, mã giả, tính đúng đắn, độ phức tạp và giới hạn.
- docs/demo.md: kịch bản trình diễn khoảng 5–7 phút, gồm so sánh, vùng bảo vệ và lưới DP.
- docs/verification.md: các kiểm tra đã thực hiện và kết quả.

Tài liệu phải phản ánh implementation thực tế.

Nguồn thuật toán tham khảo:
https://www.cs.princeton.edu/courses/archive/spring26/cos226/assignments/seam/specification.php

Trích nguồn công thức, ý tưởng và tài nguyên ảnh được sử dụng. Nếu tra cứu thêm, ưu tiên bài báo gốc và tài liệu đại học.

8. TIÊU CHÍ HOÀN THÀNH

Chỉ coi công việc hoàn thành khi:
- Ứng dụng chạy local với hướng dẫn tái lập.
- Các chức năng bắt buộc hoạt động thực sự.
- Seam được tính bằng thuật toán DP đã cài đặt.
- Vùng bảo vệ tác động đúng đến thuật toán.
- Có thể quan sát từng bước trên lưới và từng seam trên ảnh.
- Có so sánh và xuất kết quả.
- Các kiểm tra cốt lõi và production build thành công, hoặc có báo cáo rõ về trở ngại môi trường.
- Không còn placeholder hoặc TODO trong chức năng bắt buộc.
- Tài liệu đủ để sinh viên giải thích thuật toán và trình diễn sản phẩm.

Không mở rộng sang nhận diện vật thể bằng AI, đăng nhập, lưu trữ cloud, xóa vật thể hay phóng to ảnh trước khi hoàn thiện phạm vi trên.

BẮT ĐẦU NGAY

Kiểm tra workspace, nêu kế hoạch ngắn và triển khai.

Khi bàn giao, trả lời bằng tiếng Việt:
1. Đã hoàn thiện những gì.
2. Thư mục dự án và cách chạy.
3. Kết quả kiểm thử/build và kiểm tra UI.
4. Đường dẫn tài liệu.
5. Giới hạn hoặc phần chưa xác minh, nếu có.
```

## P01 — Kiểm tra nguồn dữ liệu của chế độ học

```text
ở phần chế độ học hiện tại đang là một ma trận giả lập chứ không đồng bộ với ảnh mà user upload đúng không
```

**Vai trò trong phát triển:** Phát hiện lưới độc lập, mở đầu yêu cầu chuyển trực quan sang dữ liệu ảnh hiện tại.

## P02 — Đồng bộ và zoom

```text
Sau đây là thứ tự sửa lại cấu trúc:

- Ở phần chế độ học, hãy làm đồng bộ ảnh mask, pixel, để trực quan cách mà thuật toán xử lý phía bên trong như thế nào.
- Thêm chức năng zoom in, zoom out ảnh, để user có thể vẽ đường bảo vệ một cách dễ dàng mà không bị chiếm quá nhiền phần bảo vệ so với toàn bộ ảnh.
```

**Vai trò trong phát triển:** Đồng bộ đầu vào và làm chính xác thao tác bảo vệ.

## P03 — Phản hồi sau đồng bộ

```text
theo nhận thấy bằng mắt thường thì phần chế độ học theo ảnh thật, chưa khớp hoàn toàn với ảnh
```

**Vai trò trong phát triển:** Yêu cầu tiếp tục kiểm tra quan hệ ảnh, vùng pixel và tọa độ hiển thị.

## P04 — Đặt trực quan thuật toán làm trọng tâm

```text
Thứ tôi cần và chú trọng nhất của đồ án này là trực quan hóa thuật toán, chứ không phải ứng dụng thuật toán sẽ ra sản phẩm như thế nào:

- Ở đây project đang sử dụng thuật toán quy hoạch động, thì phải trực quan cách nó hoạt động trên từng điểm ảnh, pixel như thế nào. thuật toán chạy ra sao. nó phải là thật chứ không phải mô tả sơ bộ.
```

## P05 — Làm rõ phạm vi và nhiệm vụ DP

Các câu hỏi riêng trong cùng chuỗi trao đổi:

```text
Trong project này, phạm vi của phần thuật toán DP là ở đâu? Khi nào thì thuật toán hoạt động?
```

```text
Trong project này thuật toán DP đảm nhiệm công việc gì
```

```text
Còn tác vụ giảm kích thước ảnh sẽ là chỗ nào đảm nhiệm?
```

```text
hiện tại thuật toán DP là dùng để tính energy từ RGB đúng không?
```

**Vai trò trong phát triển:** Làm rõ tính năng lượng, tìm seam bằng DP và xóa seam là các công việc riêng.

## P06 — Trực quan ứng dụng DP trên ảnh cụ thể

```text
Ở đây không phải là project hướng dẫn hoặc giảng dạy thuật toán DP trong ứng dụng xử lý điểm ảnh. Mà chỉ là project ứng dụng DP vào bài toán và trực quan hóa nó lên, ví dụ: bằng cách đưa các ảnh vào, DP hoạt động ra sao trong tấm ảnh đó, xử lý cái gì? Phần code thuật toán hoạt động như thế nào? chạy ra sao? show lên cho user thấy
```

## P07 — Kiểm tra chu trình xóa nhiều seam

```text
nhưng theo project thì nó chỉ quét seam dọc, ngang 1 lần. Nhưng khi tiến hành thu nhỏ ảnh theo px mà tôi nhập thì nó ép ảnh liên tục ? Vậy thì có phải mỗi lần xóa 1 seam đi thì thuật toán DP sẽ chạy tiếp 1 lần để tìm ra seam khác không?
```

```text
Đây là điều mà UI đang không hiển thị đúng workflow.
```

```text
phần hiển thị mã đang thực thi không đồng bộ với quy trình mà thuật toán hoạt động rồi.
```

## P08 — Yêu cầu cải thiện thiết kế

```text
Sử dụng taste skill để sửa UI, Mục tiêu là UI đơn giản, bố cục thích nghi với trải nghiệm người dùng nhất có thể.
```

```text
tôi thấy dự án chưa làm rõ, nôi bật vai trò của thuật toán DP
```

## P09 — Tập trung vào DP và đối chiếu mã

```text
Được, chú ý phần thuật toán DP này, tôi chỉ muốn trực quan thuật toán DP lên giao diện, còn những thứ còn lại là không quan trọng
```

```text
Bảng D của DP và mã của bước vào thực hiện src/core.ts có liên quan tới nhau không?
```

```text
đoạn mã nào là đoạn mã thuật toán quy hoạch động?
```

## P10 — Phát hiện hồi quy chức năng

```text
ủa rồi các chức năng ban đầu đâu mất rồi?
```

**Vai trò trong phát triển:** Khôi phục các tác vụ ảnh và giữ trực quan DP làm phần chính.

## P11 — Phản hồi UX cụ thể

```text
sửa phần UX, hiện tại khi thao tác sử dụng các chức năng cọ vẽ, bảo vệ điểm chính của ảnh thì UI bị re-render liên tục, và khi Thuật toán DP chạy thì section truy vết trong UI bị co giãn liên tục trông rất lag
```

```text
UI quá xấu, UX quá tệ
```

**Vai trò trong phát triển:** Tách nét cọ khỏi cập nhật trạng thái liên tục; ổn định chiều cao vùng thông tin.

## P12 — Mã phải theo thao tác thực thi

```text
Tôi muốn phần mã thực thi là khi thuật toán chạy dòng nào thì phần UI phải hiện thị dòng đó liên tục, chứ không phải là show đoạn mã nào đơn thuần như vậy
```

**Vai trò trong phát triển:** Bổ sung generator và checkpoint từng thao tác DP, đồng bộ snapshot và dòng nguồn.

## P13 — Đánh giá và triển khai các sửa còn lại

```text
đánh giá mức độ hoàn thiện của project
```

```text
nhận xét chú ý đến mục tiêu bài toán
```

```text
Được, tiến hành thực thi và kiểm lỗi.
```

**Vai trò trong phát triển:** Hoàn thiện bảng quyết định theo thời điểm đọc/so sánh/ghi; sửa seek, truy vết khi đổi chế độ và kiểm tra workflow cuối.

## P14 — Đối chiếu yêu cầu học phần

Sau khi cung cấp toàn văn yêu cầu bài tập lớn, sinh viên giới hạn lượt kiểm tra:

```text
Sau đây là yêu cầu tổng quát của dự án. Lượt chạy này không thêm file, sửa code mà chỉ check tiến độ
```

**Vai trò trong phát triển:** Xác định các sản phẩm còn thiếu, đặc biệt tường thuật sử dụng AI, bộ testcase, video và report nguồn/PDF. Toàn văn đề bài không được chép lại trong phụ lục này.

## P15 — Sử dụng AI để soạn bản tường thuật

```text
Bạn là một Senior Technical Writer, hãy viết báo cáo Tường thuật quá trình phát triển và sử dụng AI của project này.
```

**Vai trò trong phát triển:** Soạn `development_ai_report.md` và phụ lục này từ lịch sử, mã nguồn và kết quả xác minh, công bố cả việc AI hỗ trợ viết tài liệu.
