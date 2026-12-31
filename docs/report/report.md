# Trực quan hóa quy hoạch động trong Seam Carving

Học phần CS112

Mốc mã nguồn và thực nghiệm ngày 06 tháng 10 năm 2026

TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN

Giáo viên hướng dẫn: TS. Huỳnh Thị Thanh Thương

Sinh viên thực hiện: Bùi Quốc Thịnh

MSSV: 26410118

Bản cập nhật nội dung ngày 11 tháng 10 năm 2026; số liệu thực nghiệm vẫn thuộc mốc QA ngày 06 tháng 10 năm 2026.

Bản nguồn Word và bản PDF được tạo từ cùng một nội dung. Số liệu thuật toán, testcase và benchmark có bằng chứng máy đọc đi kèm trong dự án.

## Tóm tắt

Đồ án xây dựng demo Seam Carving chạy trong trình duyệt, cho phép đưa ảnh vào, chọn hướng dọc hoặc ngang, đặt vùng bảo vệ và quan sát quy hoạch động trên dữ liệu của ảnh hiện tại. Trọng tâm là quá trình giải: tại mỗi pixel, người dùng thấy các chi phí tiền nhiệm, phép so sánh, giá trị best và chosen, thời điểm ghi D và parent, dòng mã vừa thực thi, lựa chọn điểm cuối và truy vết seam.

Thuật toán DP tìm đường seam có tổng năng lượng nhỏ nhất trên ảnh hiện tại. Năng lượng RGB là đầu vào được chuẩn bị trước; việc xóa pixel được thực hiện bởi hàm removeSeam. Khi giảm nhiều pixel, ứng dụng tính lại năng lượng và chạy lại DP sau mỗi lần xóa. Mask cứng loại các pixel bảo vệ khỏi đường đi.

Ví dụ xuyên suốt dùng IMG-05.png kích thước 4 × 5 từ bộ testcase. Toàn bộ 20 giá trị E, D và parent khớp oracle Python vét cạn; thao tác ghi D tại (2,2), cost cuối và dữ liệu sau xóa cũng được đối chiếu trên demo trình duyệt. Bộ QA hiện có 37 ca Vitest, 97 mục kiểm tra dữ liệu và 34 ca UI đều qua trong phạm vi đã chạy. Báo cáo phân biệt kết quả tự động với các mục cảm ứng thật, trình duyệt khác và đánh giá người dùng chưa thực hiện.

Báo cáo trình bày mô hình, cấu trúc dữ liệu, thiết kế và chứng minh thuật toán, ví dụ theo từng bước, quá trình phát triển cùng AI, thiết kế thực nghiệm và đánh giá. Chương sử dụng AI ghi vấn đề phát hiện khi preview, yêu cầu đã chuẩn hóa, cách sửa và bằng chứng kiểm chứng; preview của sinh viên được phân biệt với kiểm thử tự động do trợ lý thực hiện.

## Mục lục

Mục lục tự động trong bản Word và PDF.

## 1 Giới thiệu bài toán

### 1.1 Định hướng và lý do lựa chọn

Em chọn Seam Carving vì bài toán này thể hiện rõ cách quy hoạch động xây dựng lời giải từ những quyết định nhỏ. Mỗi pixel xét tối đa ba tiền nhiệm ở hàng trước; chi phí tốt nhất được lưu và dùng cho các ô tiếp theo. Bảng chi phí và đường seam giúp em quan sát cấu trúc con tối ưu, bài toán con gối nhau và quan hệ giữa quyết định với kết quả.

Mục tiêu của em là giải thích DP thực sự xử lý từng pixel trên ảnh đầu vào. Sau mỗi lần AI triển khai, em luôn mở preview và chạy lại các workflow liên quan, kiểm tra cách thao tác, dữ liệu hiển thị và kết quả rồi phản hồi để điều chỉnh. Các phép kiểm thử tự động do trợ lý thực hiện được ghi riêng trong báo cáo [4].

### 1.2 Nguồn gốc và ứng dụng

Seam Carving được Avidan và Shamir công bố năm 2007 như một phương pháp thay đổi kích thước ảnh theo nội dung [1]. Đường seam nối liên tiếp qua ảnh; loại bỏ seam làm giảm một đơn vị chiều rộng hoặc chiều cao. Bài toán có ứng dụng trong điều chỉnh ảnh cho khung hiển thị và biên tập ảnh. Mức giữ nội dung phụ thuộc hàm năng lượng và cách lựa chọn seam.

Đồ án dùng dual gradient RGB với quy tắc quấn vòng ở biên khi tính E, theo đặc tả bài tập Seam Carving của Princeton [2]. Mã lõi tự cài trong TypeScript [3]. Phiên bản này triển khai tìm và xóa seam với mask cứng; không triển khai chèn seam, forward energy hay mô hình nhận biết vật thể.

### 1.3 Mục tiêu và tiêu chí hoàn thành

- Input: mở PNG/JPEG hoặc ảnh mẫu, chọn hướng xử lý, cỡ cọ và mask bảo vệ.

- Quá trình: quan sát thao tác DP trên ảnh làm việc thật, dừng hoặc tiếp tục theo từng dòng, pixel hoặc nhịp.

- Output: xem seam và tổng năng lượng; khi yêu cầu xóa, nhận ảnh nhỏ hơn đúng một pixel mỗi lượt cùng lịch sử.

- Kiểm chứng: đối chiếu toàn bộ E, D, parent, seam và dữ liệu sau xóa; lưu testcase, oracle, log và mẫu thời gian.

Tiêu chí chính là dữ liệu trực quan khớp thuật toán đang chạy. Ảnh sau xóa xác nhận seam được áp dụng đúng; chất lượng thị giác và ngữ nghĩa chưa được đánh giá định lượng.

## 2 Mô tả và mô hình bài toán

### 2.1 Phát biểu bài toán

Cho ảnh màu I kích thước W × H, một mask nhị phân M có cùng kích thước và một hướng xử lý. Với hướng dọc, hãy tìm một dãy s = (s₀,…,sₕ₋₁), trong đó sᵧ là cột của pixel được chọn ở hàng y, sao cho đường đi liên thông, không qua pixel bảo vệ và có tổng năng lượng nhỏ nhất. Với hướng ngang, mỗi cột chọn một hàng và áp dụng điều kiện tương tự. Nếu không có đường khả thi, trả về không có seam.

**Công thức:** 0 ≤ sᵧ < W,   |sᵧ − sᵧ₋₁| ≤ 1,   M[y,sᵧ] = 0

**Công thức:** C(s) = ∑ E(sᵧ,y),   y = 0,…,H−1

Nếu người dùng yêu cầu giảm kích thước, xóa seam tìm được và lặp trên ảnh mới cho tới kích thước đích hoặc cho tới khi mask chặn mọi đường. Mỗi lượt giải tối ưu trên ảnh hiện tại; việc nối các lượt giải không bảo đảm chuỗi xóa tối ưu toàn cục.

### 2.2 Input và Output

**Bảng 1. Mô hình đầu vào và đầu ra**

| Thành phần | Dữ liệu và ý nghĩa |
| --- | --- |
| Ảnh | PNG/JPEG; decode thành RGBA 8 bit theo thứ tự hàng. |
| Mask | M = 1 là pixel không được đi qua; M = 0 là pixel có thể xét. |
| Hướng | Dọc giảm W; ngang giảm H. |
| Kích thước đích | Số nguyên từ 1 đến chiều hiện tại − 1 trong hướng đang chọn. |
| Kết quả DP | Seam, cost, E, D, parent; null nếu không có seam khả thi. |
| Kết quả thao tác ảnh | Ảnh và mask sau xóa; lịch sử tóm tắt; PNG xuất. |

Tọa độ (x,y) tính từ góc trên trái, x là cột và y là hàng, đều bắt đầu từ 0. Khi trình bày ma trận, báo cáo viết D[y,x] để tránh nhầm thứ tự. Seam dọc có H phần tử; seam ngang có W phần tử, phần tử thứ x chứa chỉ số hàng.

### 2.3 Điều kiện và ràng buộc

UI nhận PNG/JPEG tối đa 12 MiB (12 × 1024 × 1024 byte). Cạnh dài ảnh làm việc tối đa 640 pixel; ảnh lớn được decode và giảm kích thước trước khi tạo Raster. Tất cả tọa độ, E, D và seam thuộc ảnh làm việc, có thông báo rõ khi giảm độ phân giải. Ảnh IMG-05 nhỏ nên giữ nguyên 4 × 5 và RGB được kiểm tra trùng fixture.

Mask cứng không làm tăng E bằng một hằng số lớn; nó khiến chi phí D của pixel bảo vệ không hữu hạn. Seam không quấn vòng ở biên. Kênh alpha được giữ trong dữ liệu ảnh nhưng không tham gia tính năng lượng. Với W = 1 hoặc H = 1, gradient theo chiều có một phần tử bằng 0. Không xóa seam nếu chiều cần giảm đã bằng 1.

Ứng dụng chỉ upload ảnh; file mask trong bộ testcase dùng cho runner và đối chiếu, không phải một chức năng import mask của UI. Khi minh họa tương tác, người dùng tô đúng vị trí bằng cọ. Cỡ cọ theo pixel ảnh và zoom chỉ thay đổi cách hiển thị, không đổi dữ liệu đầu vào.

### 2.4 Ví dụ Input và Output

**Bảng 2. Ví dụ đầu vào và đầu ra khớp dữ liệu của dự án**

| Đầu vào | Kết quả kỳ vọng |
| --- | --- |
| IMG-05; 4 × 5; không mask; dọc | s = [3,3,2,2,1]; cost = 1255.342965895559. Xóa: 3 × 5. |
| IMG-05; 4 × 5; không mask; ngang | s = [2,1,2,1]; cost = 859.2115398757535. Xóa: 4 × 4. |
| IMG-05; bảo vệ pixel (2,2); dọc | s = [2,1,0,0,1]; cost = 1305.1548232175312. |
| Ảnh với toàn bộ pixel được bảo vệ | Không có seam khả thi; giữ nguyên ảnh. |

## 3 Thiết kế cấu trúc dữ liệu và thuật toán

### 3.1 Biểu diễn dữ liệu

Raster chứa width, height, data và mask. Các mảng phẳng dùng chỉ số i = yW + x; pixel RGBA nằm ở 4i…4i+3. Kiểu dữ liệu có kích thước cố định giúp truy cập trực tiếp, chuyển dữ liệu cho Worker và kiểm tra byte sau xóa. Ứng dụng không tạo một đồ thị tường minh cho từng pixel.

**Bảng 3. Cấu trúc dữ liệu chính trong core và phiên quan sát**

| Thành phần | Kiểu | Tổ chức và vai trò |
| --- | --- | --- |
| data | Uint8ClampedArray | 4WH phần tử R,G,B,A; giá trị 0…255. |
| mask | Uint8Array | WH phần tử; 0 hoặc 1. |
| energy | Float64Array | WH năng lượng riêng từng pixel. |
| dist | Float64Array | WH chi phí tối ưu; khởi tạo ∞. |
| parent | Int32Array | WH cột tiền nhiệm trong lõi; khởi tạo −1. |
| seam | number[] | H phần tử trong bài toán dọc đã định hướng. |
| Cờ quan sát | Uint8Array | Phân biệt đã ghi D, đã ghi parent và đã gửi pixel truy vết. |
| InstructionEvent | Đối tượng | Dòng nguồn, locals, sự kiện pixel và loại ghi vừa thực hiện. |

Giá trị ∞ ban đầu không đồng nghĩa với một ô đã được tính là không khả thi. Phiên quan sát dùng cờ ghi riêng; trước dòng gán, D hoặc parent trên UI hiện chưa ghi. Hàng đầu có parent = −1 sau khi đã ghi, biểu thị không có tiền nhiệm, khác với parent chưa được xử lý.

### 3.2 Chuẩn bị năng lượng từ RGB

energyDetailAt lấy hai pixel lân cận theo mỗi trục, tính tổng bình phương chênh lệch R, G, B rồi lấy căn bậc hai. energyOf hoặc bước prepareEnergy tính E cho toàn ảnh hiện tại. Đây là bước chuẩn bị dữ liệu, chưa điền ô D nào [3].

**Công thức:** E(x,y) = √(Δx²(x,y) + Δy²(x,y))

**Công thức:** Δx²(x,y) = ∑ (I꜀(x+1,y) − I꜀(x−1,y))²,   c ∈ {R,G,B}

**Công thức:** Δy²(x,y) = ∑ (I꜀(x,y+1) − I꜀(x,y−1))²,   c ∈ {R,G,B}

Trong công thức, các chỉ số lân cận dùng modulo W hoặc H ở biên. Pixel thuộc vùng đổi màu mạnh thường có E lớn. E là tín hiệu theo gradient và không tự xác định tầm quan trọng ngữ nghĩa của vật thể.

### 3.3 Ý tưởng quy hoạch động

Xem ảnh như một DAG ngầm: mỗi pixel là một đỉnh, trọng số đỉnh là E; cung đi từ hàng y−1 đến hàng y với độ lệch cột tối đa 1. Mọi đường kết thúc ở (x,y) phải đi qua một trong tối đa ba tiền nhiệm. Các đường tới những pixel khác nhau dùng lại cùng chi phí của hàng trước, nên lưu D thay vì liệt kê mọi đường.

Đặt D[y,x] là tổng năng lượng nhỏ nhất của đường hợp lệ từ hàng 0 đến (x,y). P(x) là tập {x−1,x,x+1} nằm trong [0,W−1]. Quy tắc cập nhật trong dự án được xác định như sau [3].

**Bảng 4. Trạng thái và công thức truy hồi**

| Điều kiện | Giá trị D[y,x] và parent |
| --- | --- |
| M[y,x] = 1 | D = ∞; parent = −1. |
| M[y,x] = 0 và y = 0 | D = E(x,0); parent = −1. |
| y > 0; có tiền nhiệm hữu hạn | p* = argmin D[y−1,p], p ∈ P(x); D = E(x,y) + D[y−1,p*]; parent = p*. |
| Mọi tiền nhiệm đều ∞ | D = ∞; parent = −1. |

Các ô được xử lý từ trái qua phải rồi từ trên xuống dưới. Vòng tiền nhiệm duyệt từ cột nhỏ đến lớn và chỉ cập nhật khi value < best; nếu bằng nhau thì giữ lựa chọn trước. Điểm cuối cũng duyệt trái qua phải. Vì vậy quy tắc phá hòa xác định là chọn tiền nhiệm trái nhất và điểm cuối trái nhất trong các lựa chọn bằng chi phí, không phải chọn đường có chỉ số nhỏ nhất từ đầu xuống cuối.

### 3.4 Mã thuật toán và mã giả

DP nằm trong lớp DpStepper của src/core.ts. Đoạn dưới trích các thao tác tính tại hàng y > 0; các dòng gửi checkpoint được lược để đọc rõ phép truy hồi, số dòng vẫn theo source tại mốc báo cáo. UI trích source thật qua sourceTrace.ts; không sử dụng đoạn mã giả này để tính kết quả [3].

```text
128  for (let px = Math.max(0, x - 1); px <= Math.min(w - 1, x + 1); px++) {
130  const value = this.dist[(y - 1) * w + px];
132  candidates.push({ x: px, value });
134  if (value < best) {
136  best = value;
138  chosen = px;
140  } else {
142  }
143  }
144  }
145  if (Number.isFinite(best)) {
147  this.dist[i] = this.energy[i] + best;
149  this.parent[i] = chosen;
151  } else {
153  }
```

Mã giả dưới đây mô tả một lượt tìm seam dọc đầy đủ. Điền D, chọn điểm cuối và truy vết đều nằm trong core; removeSeam dùng đường đã tìm để tạo ảnh mới.

```text
Khởi tạo D = infinity; parent = -1
for y = 0..H-1:
  for x = 0..W-1:
    if M[y,x] = 1: tiếp tục
    if y = 0: D[y,x] = E[x,y]; tiếp tục
    chọn p trong P(x) có D[y-1,p] nhỏ nhất
    if D[y-1,p] hữu hạn:
      D[y,x] = E[x,y] + D[y-1,p]
      parent[y,x] = p
chọn x có D[H-1,x] hữu hạn nhỏ nhất
if không có x: trả về không có seam
for y = H-1..0:
  seam[y] = x
  x = parent[y,x]
trả về seam và cost
```

### 3.5 Tính đúng đắn

Cơ sở: ở hàng đầu, đường tới pixel không bảo vệ (x,0) chỉ chứa pixel đó, nên D[0,x] = E(x,0) là tối ưu. Pixel bảo vệ không có đường hợp lệ và có D = ∞.

Bước quy nạp: giả sử mọi D ở hàng y−1 là chi phí tối ưu tới hàng ấy. Bất kỳ seam hợp lệ tới (x,y) có tiền nhiệm p trong P(x). Nếu phần đường trước đó không tối ưu tới p, thay nó bằng đường rẻ hơn tới p sẽ tạo đường rẻ hơn tới (x,y), mâu thuẫn tính tối ưu. Vì vậy một đường tối ưu tới (x,y) gồm đường tối ưu tới một tiền nhiệm và pixel hiện tại. Chọn tiền nhiệm có D nhỏ nhất rồi cộng E cho kết quả đúng. Nếu mọi tiền nhiệm không khả thi hoặc ô bị bảo vệ thì không thể tạo đường hữu hạn.

Suy ra bằng quy nạp, mọi D sau khi điền bảng đúng theo định nghĩa. Min của hàng cuối là cost tối ưu của seam dọc. Mỗi parent được chọn từ một tiền nhiệm hợp lệ, nên truy vết tạo đường liên thông và không qua mask. Khi không có giá trị hữu hạn ở hàng cuối, không có seam khả thi. Phá hòa không thay đổi giá trị tối ưu, chỉ xác định đường được trả về.

Đối với hướng ngang, phép chuyển vị ánh xạ pixel (x,y) thành (y,x), giữ RGB, mask và quan hệ lân cận. Bài toán trở thành seam dọc trên H × W, nên chứng minh áp dụng tương tự. Các sự kiện trên UI được đổi trở lại tọa độ ảnh gốc.

### 3.6 Độ phức tạp và vai trò của DP

**Bảng 5. Chi phí một lượt trên ảnh hiện tại**

| Công đoạn | Thời gian | Bộ nhớ phụ |
| --- | --- | --- |
| Chuẩn bị E | Θ(WH) | Θ(WH) |
| Điền D và parent | Θ(WH) | Θ(WH) |
| Chọn điểm cuối | Θ(W) dọc; Θ(H) ngang | Θ(1) ngoài mảng |
| Truy vết | Θ(H) dọc; Θ(W) ngang | Θ(H) hoặc Θ(W) |
| Chuyển vị hoặc xóa seam | Θ(WH) | Θ(WH) |

Mỗi ô D xét tối đa ba tiền nhiệm, nên lõi DP có Θ(WH) thời gian. Bản này lưu đầy đủ D và parent để trực quan, thay vì chỉ giữ hai hàng chi phí. Số đường có thể tăng theo hàm mũ khi liệt kê; DP tái sử dụng kết quả hàng trước để tránh tính nhiều lần cùng bài toán con.

**Công thức:** Tₖ = Θ(H ∑ (W−i)) = Θ(H(kW − k(k−1)/2)),   i = 0,…,k−1

Công thức áp dụng với k seam dọc, 0 < k < W; hướng ngang đổi W và H. Mỗi lượt tính lại E, DP và sao chép ảnh. Dựng đường từ parent tốn thêm O(H) hoặc O(W) ở cuối mỗi nhịp, tách khỏi lõi. Lịch sử lưu O(k) bản ghi, không giữ các bảng cũ.

## 4 Ví dụ minh họa khớp demo

### 4.1 Dữ liệu và quy tắc đối chiếu

Ví dụ dùng testcases/images/IMG-05.png, 4 cột và 5 hàng, ảnh nhiễu RGB xác định với seed 117; alpha của mọi pixel bằng 255, không mask. Ảnh này do bộ sinh dữ liệu tạo, không lấy từ một ma trận E tùy ý. Core được chạy trực tiếp để tạo docs/assets/example.json; E, D, parent được đối chiếu đủ 20 ô với oracle Python vét cạn. Dữ liệu browser decode được xác nhận trùng byte fixture.

Các bảng E và D làm tròn ba chữ số sau dấu chấm; UI hiện một chữ số sau dấu chấm. Core dùng Float64; quyết định và tổng cost tính từ số đầy đủ, không cộng các số đã làm tròn. Cột x và hàng y bắt đầu từ 0. Trước khi ghi D, ô chưa xử lý có giá trị khởi tạo ∞ trong core nhưng UI ghi chưa xử lý, không kết luận ô ấy bất khả thi.

**Bảng 6. Toàn bộ RGB của ảnh IMG-05**

| y / x | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| 0 | (72, 228, 238) | (255, 92, 26) | (198, 212, 7) | (77, 225, 220) |
| 1 | (232, 63, 184) | (12, 160, 23) | (81, 101, 97) | (100, 209, 163) |
| 2 | (191, 245, 26) | (92, 52, 91) | (23, 43, 20) | (83, 123, 150) |
| 3 | (212, 88, 24) | (181, 237, 44) | (17, 239, 190) | (15, 138, 61) |
| 4 | (37, 242, 163) | (194, 205, 230) | (202, 184, 87) | (136, 200, 247) |

![Hình 1. Ảnh thật được phóng theo từng pixel và các seam tính từ core](../assets/example-pixels.png)

### 4.2 Tính E tại pixel quan sát

Chọn pixel (2,2). Hai láng giềng ngang là (1,2) = (92,52,91) và (3,2) = (83,123,150); hai láng giềng dọc là (2,1) = (81,101,97) và (2,3) = (17,239,190). Chênh lệch RGB ngang là (−9,71,59), dọc là (−64,138,93).

**Công thức:** Δx² = (−9)² + 71² + 59² = 8603

**Công thức:** Δy² = (−64)² + 138² + 93² = 31789

**Công thức:** E(2,2) = √(8603 + 31789)

E(2,2) = 200.97761069333072. Sau bước prepareEnergy, E có đủ 20/20 pixel, D đã hoàn tất 0/20 pixel và chưa có seam. Bảng E toàn ảnh dưới đây là đầu vào thật cho DP.

**Bảng 7. Ma trận năng lượng E từ RGB**

| y / x | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| 0 | 396.883 | 384.046 | 329.604 | 279.152 |
| 1 | 298.562 | 253.393 | 298.496 | 217.150 |
| 2 | 187.691 | 322.483 | 200.978 | 302.876 |
| 3 | 283.090 | 376.186 | 306.687 | 326.388 |
| 4 | 297.782 | 251.376 | 265.814 | 270.294 |

### 4.3 Các lần ghi D và parent

Core điền theo chỉ số i = yW + x. Bảng sau liệt kê toàn bộ 20 lần hoàn tất pixel. Mỗi dòng xác định ô được ghi, các chi phí tiền nhiệm đã có, parent và D mới. Mọi ô ở các bước trước giữ nguyên; các ô ở các bước sau chưa được xử lý. Vì vậy bảng này xác định trạng thái dữ liệu sau mỗi bước, không chỉ trạng thái cuối.

**Bảng 8. Trạng thái sau từng pixel của lượt DP dọc**

| Bước | Pixel | E | D tiền nhiệm | parent | D ghi |
| --- | --- | --- | --- | --- | --- |
| 1 | (0,0) | 396.883 | Biên bắt đầu | -1 | 396.883 |
| 2 | (1,0) | 384.046 | Biên bắt đầu | -1 | 384.046 |
| 3 | (2,0) | 329.604 | Biên bắt đầu | -1 | 329.604 |
| 4 | (3,0) | 279.152 | Biên bắt đầu | -1 | 279.152 |
| 5 | (0,1) | 298.562 | p=0: 396.883; p=1: 384.046 | 1 | 682.607 |
| 6 | (1,1) | 253.393 | p=0: 396.883; p=1: 384.046; p=2: 329.604 | 2 | 582.997 |
| 7 | (2,1) | 298.496 | p=1: 384.046; p=2: 329.604; p=3: 279.152 | 3 | 577.649 |
| 8 | (3,1) | 217.150 | p=2: 329.604; p=3: 279.152 | 3 | 496.302 |
| 9 | (0,2) | 187.691 | p=0: 682.607; p=1: 582.997 | 1 | 770.689 |
| 10 | (1,2) | 322.483 | p=0: 682.607; p=1: 582.997; p=2: 577.649 | 2 | 900.131 |
| 11 | (2,2) | 200.978 | p=1: 582.997; p=2: 577.649; p=3: 496.302 | 3 | 697.280 |
| 12 | (3,2) | 302.876 | p=2: 577.649; p=3: 496.302 | 3 | 799.178 |
| 13 | (0,3) | 283.090 | p=0: 770.689; p=1: 900.131 | 0 | 1053.779 |
| 14 | (1,3) | 376.186 | p=0: 770.689; p=1: 900.131; p=2: 697.280 | 2 | 1073.466 |
| 15 | (2,3) | 306.687 | p=1: 900.131; p=2: 697.280; p=3: 799.178 | 2 | 1003.967 |
| 16 | (3,3) | 326.388 | p=2: 697.280; p=3: 799.178 | 2 | 1023.667 |
| 17 | (0,4) | 297.782 | p=0: 1053.779; p=1: 1073.466 | 0 | 1351.560 |
| 18 | (1,4) | 251.376 | p=0: 1053.779; p=1: 1073.466; p=2: 1003.967 | 2 | 1255.343 |
| 19 | (2,4) | 265.814 | p=1: 1073.466; p=2: 1003.967; p=3: 1023.667 | 2 | 1269.781 |
| 20 | (3,4) | 270.294 | p=2: 1003.967; p=3: 1023.667 | 2 | 1274.261 |

Sau các bước 4, 8, 12, 16 và 20, lần lượt có 1, 2, 3, 4 và 5 hàng D được điền. Chẳng hạn, sau bước 8 chỉ hai hàng đầu có các giá trị trong bảng D phía dưới; ba hàng còn lại chưa xử lý. Sau bước 12 thêm hàng y = 2. Một pixel chưa xử lý không được đọc như tiền nhiệm vì DP chỉ đọc hàng trước đã hoàn tất.

**Bảng 9. Bảng D sau 20 pixel**

| y / x | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| 0 | 396.883 | 384.046 | 329.604 | 279.152 |
| 1 | 682.607 | 582.997 | 577.649 | 496.302 |
| 2 | 770.689 | 900.131 | 697.280 | 799.178 |
| 3 | 1053.779 | 1073.466 | 1003.967 | 1023.667 |
| 4 | 1351.560 | 1255.343 | 1269.781 | 1274.261 |

**Bảng 10. Bảng parent với giá trị là cột của hàng trước**

| y / x | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| 0 | -1 | -1 | -1 | -1 |
| 1 | 1 | 2 | 3 | 3 |
| 2 | 1 | 2 | 3 | 3 |
| 3 | 0 | 2 | 2 | 2 |
| 4 | 0 | 2 | 2 | 2 |

### 4.4 Thao tác từng dòng tại pixel 2 2

Tại (2,2), i = 10. Ba tiền nhiệm là (1,1), (2,1), (3,1), có D lần lượt 582.997284, 577.648519, 496.302006. Trước quyết định, best = ∞, chosen = −1; D[2,2] và parent[2,2] chưa được ghi. Bảng này mô tả các checkpoint thực, được lưu đầy đủ trong example.json.

**Bảng 11. Đọc so sánh chọn và lưu ở pixel quan sát**

| Thao tác | Trạng thái sau thao tác |
| --- | --- |
| Đọc D[1,1] | value = 582.997284; best vẫn ∞; chosen vẫn −1. |
| So sánh value < best | Đúng; D và parent hiện tại chưa ghi. |
| best = value | best = 582.997284; chosen vẫn −1. |
| chosen = px | chosen = 1. |
| Đọc rồi so sánh D[1,2] | 577.648519 < 582.997284 là đúng. |
| Cập nhật best rồi chosen | best = 577.648519; sau dòng chọn, chosen = 2. |
| Đọc rồi so sánh D[1,3] | 496.302006 < 577.648519 là đúng. |
| Cập nhật best rồi chosen | best = 496.302006; sau dòng chọn, chosen = 3. |
| Ghi this.dist[i] | D[2,2] = 200.977611 + 496.302006 = 697.279617; parent chưa ghi. |
| Ghi this.parent[i] | parent[2,2] = 3, nghĩa là pixel (3,1). |
| Hoàn tất pixel | dpDone chuyển 10 thành 11; thuật toán tiếp tục (3,2). |

Đường tối ưu tới (2,2) lúc này là (3,0) → (3,1) → (2,2). Trước thao tác ghi parent, đường vàng phản ánh chosen tạm thời; sau thao tác ghi parent, nó tương ứng quyết định đã lưu. Đường này mới kết thúc ở hàng y = 2, chưa phải seam tối ưu toàn ảnh.

![Hình 2. Mã nguồn thật dừng tại dòng ghi D của (2,2)](../assets/demo-d-write.png)

![Hình 3. D tại (2,2) đã ghi 697.3 trong khi parent còn chưa ghi](../assets/demo-d-state.png)

![Hình 4. Bước tiếp theo dừng tại dòng ghi parent trong core.ts](../assets/demo-parent-write.png)

![Hình 5. Quyết định đã lưu parent của (2,2) là (3,1)](../assets/demo-parent-state.png)

### 4.5 Chọn điểm cuối và truy vết

Hàng cuối D[4,*] = [1351.560410, 1255.342966, 1269.780598, 1274.261038]. Khi duyệt cột 0…3, min chuyển từ ∞ sang cột 0 rồi sang cột 1; hai cột sau không cải thiện. Điểm cuối là (1,4), cost = 1255.342965895559.

**Bảng 12. Truy vết ngược rồi trả seam theo thứ tự từ trên xuống**

| Thứ tự truy vết | Pixel gán seam | parent đọc | Pixel tiếp |
| --- | --- | --- | --- |
| 1 | seam[4] = 1 | parent[4,1] = 2 | (2,3) |
| 2 | seam[3] = 2 | parent[3,2] = 2 | (2,2) |
| 3 | seam[2] = 2 | parent[2,2] = 3 | (3,1) |
| 4 | seam[1] = 3 | parent[1,3] = 3 | (3,0) |
| 5 | seam[0] = 3 | parent[0,3] = −1 | Kết thúc |

Seam dọc cuối là [3,3,2,2,1], đi qua (3,0), (3,1), (2,2), (2,3), (1,4). Độ lệch cột liên tiếp là 0,1,0,1, đều không quá 1. Tổng E của năm pixel bằng cost; mask bằng 0 nên đường hợp lệ. Xem một seam chỉ tìm đường và giữ kích thước 4 × 5.

![Hình 6. Kết quả seam dọc và cost trên chính demo IMG-05](../assets/demo-seam.png)

### 4.6 Xóa seam và chạy lại

removeSeam xóa đúng một pixel ở mỗi hàng, sao chép các pixel còn lại theo thứ tự và cập nhật mask cùng vị trí. Ảnh 4 × 5 trở thành 3 × 5. Không có nội suy ảnh ở bước này. Phiên DP mới có D hoàn tất 0; E được tính lại vì các pixel lân cận đã đổi.

**Bảng 13. Ba lượt xóa dọc với DP được tính lại mỗi lượt**

| Lượt | Kích thước đầu | Seam trên ảnh hiện tại | Cost làm tròn | Kích thước sau |
| --- | --- | --- | --- | --- |
| 1 | 4 × 5 | [3, 3, 2, 2, 1] | 1255.342965896 | 3 × 5 |
| 2 | 3 × 5 | [0, 1, 2, 2, 1] | 1209.765176690 | 2 × 5 |
| 3 | 2 × 5 | [1, 0, 0, 0, 0] | 766.342785956 | 1 × 5 |

Seam lượt hai [0,1,2,2,1] dùng tọa độ của ảnh 3 × 5, không phải ảnh đầu vào 4 × 5. Cost và đường khác lượt một là bằng chứng lần chạy mới. Hash byte RGBA sau lượt một được kiểm tra cả bằng runner lẫn trên canvas demo. Dữ liệu hash đầy đủ lưu trong testcases/expected/IMG-05.json và docs/assets/demo-validation.json.

![Hình 7. Ảnh sau xóa có kích thước 3 × 5 và D khởi tạo lại](../assets/demo-after-remove.png)

### 4.7 Hướng ngang và mask bảo vệ

Trên cùng ảnh gốc, DP ngang trả seam [2,1,2,1], nghĩa là chọn các pixel (0,2), (1,1), (2,2), (3,1), cost = 859.2115398757535. Xóa cho ảnh 4 × 4. Core xử lý bằng chuyển vị; UI hiển thị những tọa độ vật lý này. Hai hướng là hai bài toán chạy theo lựa chọn, không phải mặc định vẽ đồng thời hai seam để xóa.

Nếu bảo vệ duy nhất (2,2), E không đổi nhưng D[2,2] = ∞ và parent = −1. Min ở hàng cuối trở thành D[4,1] = 1305.1548232175312; seam dọc mới là [2,1,0,0,1], tránh pixel được bảo vệ. Các bảng của biến thể được lưu trong example.json. Đây là biến thể do core kiểm chứng; ảnh màn hình trong chương này thuộc lượt không mask.

### 4.8 Kịch bản tái hiện trên demo

- Chạy npm.cmd run dev; chọn từ máy testcases/images/IMG-05.png. Kiểm tra ảnh 4 × 5, hướng DP dọc và không mask.

- Giữ chế độ Từng dòng lệnh. Chọn Xem pixel rồi chạm pixel (2,2); dùng cửa sổ RGB để xác nhận vị trí. Bấm Xem DP chọn đường trên ảnh: 10 pixel trước điểm chọn được tính, thuật toán dừng trước (2,2).

- Bấm Bước tiếp để đọc ba tiền nhiệm và theo dõi best/chosen. Dừng tại this.dist[i] = this.energy[i] + best; đối chiếu UI hiện D = 697.3 và parent chưa ghi. Bấm tiếp để thấy parent (3,1).

- Chọn Xem một seam hoặc chạy hết lượt. Đối chiếu seam [3,3,2,2,1] và cost 1255.3 đã làm tròn trên UI.

- Chọn Xóa một seam; kiểm tra 3 × 5 và bảng mới chưa điền. Nhập rộng đích 1 rồi Thu nhỏ đến đích để quan sát hai lượt tiếp theo.

- Reset ảnh gốc, chọn DP ngang và xem seam. Reset lần nữa nếu muốn thử mask: cỡ cọ 1 px, zoom, tô (2,2), rồi chạy dọc để đối chiếu biến thể.

## 5 Thiết kế chức năng và giao diện

### 5.1 Kiến trúc thực thi

App.tsx giữ ảnh gốc, ảnh hiện tại, mask, hướng, trạng thái thao tác và lịch sử. ImageLearningLab quản lý điều khiển quan sát; lessonWorker.ts thực thi LearningSession ở Worker; LearningSession sử dụng DpStepper và biến sự kiện lõi thành dữ liệu hiển thị. DecisionStep trình bày quyết định; sourceTrace đọc core.ts?raw để xác định số dòng nguồn. Canvas hiển thị ảnh, mask, tiến độ và các đường đọc từ parent [3].

```text
Ảnh hoặc thao tác người dùng
  -> App / ImageLearningLab
  -> lessonWorker / LearningSession
  -> energyDetailAt -> DpStepper -> seam
  -> snapshot / dòng mã / bảng D / đường trên Canvas
  -> removeSeam khi có yêu cầu xóa
  -> ảnh mới -> một phiên DP mới
```

Phiên quan sát chạy trên toàn ảnh hiện tại. Cửa sổ tối đa 6 × 5 pixel là vùng đọc chi tiết của ảnh đó, không phải một bài toán nhỏ độc lập. Khi chọn điểm quan sát, Worker tính các ô trước điểm đó rồi dừng; hàng hoặc cột trước đã có dữ liệu nên người dùng thấy đúng các chi phí tiền nhiệm.

### 5.2 Điều khiển và mức chi tiết

Ở chế độ từng dòng, stepInstruction tiếp tục generator executeStep tới checkpoint sau thao tác thực tế. Sự kiện mang source, locals và loại ghi; UI tô dòng vừa chạy và tự cuộn. Chế độ pixel hoặc nhanh dùng step để tiêu thụ cùng generator đến sự kiện hoàn tất. Chuyển tốc độ giữa một pixel không tính lại quyết định đã làm.

Các mức chạy là từng dòng, 1, 32, 512 hoặc 4096 pixel mỗi nhịp. Các tác vụ toàn ảnh xem/xóa/thu nhỏ mặc định dùng 4096 pixel mỗi nhịp. Ở chế độ nhanh, giao diện hiện thao tác cuối nhịp; muốn đọc từng thao tác phải dùng từng dòng. Đây là instrumentation các thao tác DP, không phải debugger cho mọi lệnh JavaScript. E chuẩn bị trước và removeSeam không có cùng mức checkpoint.

Đổi ảnh, mask hoặc hướng làm phiên cũ mất hiệu lực. UI không áp dụng reply cũ cho đầu vào mới. Tạm dừng giữ trạng thái đang thực hiện; hủy giữ ảnh đã có; reset khôi phục ảnh gốc và xóa mask cùng lịch sử. Chu trình thu nhỏ đi qua tính D, chọn điểm cuối, truy vết, giữ seam để nhìn rồi xóa và khởi tạo lại.

### 5.3 Zoom và cọ bảo vệ

geometry.ts đổi tọa độ pointer trong hình chữ nhật canvas về pixel ảnh; tỷ lệ hiển thị được tính từ kích thước dữ liệu và kích thước canvas trên màn hình. Zoom trong khoảng 50%…800% so với vừa khung; cọ từ 1…80 pixel ảnh. Nét kéo nội suy giữa các điểm để không đứt quãng.

Trong lúc kéo, mask tạm giữ bằng ref và vẽ trực tiếp lên lớp canvas riêng. Khi pointer kết thúc, commit một mask mới và khởi tạo lại phiên. Việc này giảm cập nhật DOM vùng DP trong một nét. Khung mã và chi tiết có chiều cao cố định với cuộn riêng, hạn chế co giãn khi dữ liệu thay đổi. Chú giải chữ bổ sung nghĩa cho màu và các giá trị không khả thi.

### 5.4 Các tác vụ ảnh và giới hạn giao diện

Các chức năng xem/xóa một seam, thu nhỏ đến đích, lịch sử, xuất PNG và so sánh vẫn có thể truy cập trong phần thao tác ảnh. Trên màn hình nhỏ, vùng ảnh và trực quan DP được xếp theo chiều dọc. Phần so sánh trình bày ảnh gốc cùng kết quả co giãn thông thường và Seam Carving ở kích thước đích. Đồ án dùng chúng để kiểm tra kết quả và cung cấp ngữ cảnh, chưa thực hiện một thí nghiệm chấm chất lượng ảnh với người dùng.

### 5.5 Luồng thao tác và thông tin cần giới thiệu trong demo

Luồng demo đầy đủ bắt đầu từ vùng chọn đầu vào. Người dùng bấm Chọn từ máy để mở PNG/JPEG hoặc chọn một ảnh mẫu. Tên ảnh, kích thước ảnh làm việc và thông báo giảm độ phân giải giúp xác định đúng dữ liệu đang xử lý. Ảnh vượt giới hạn có thể được chuẩn bị về cạnh dài 640 pixel; màu, tọa độ và các bảng sau đó thuộc ảnh làm việc. E đã được chuẩn bị ở trạng thái sẵn sàng, còn bộ đếm D vẫn bằng 0. Điều này phân biệt đầu vào của DP với phần DP chưa thực thi.

Ở vùng ảnh, DP dọc và DP ngang thay đổi hướng tìm seam. Các nút zoom chỉ thay đổi tỷ lệ hiển thị. Xem pixel chọn vị trí quan sát; Cọ vẽ tạo vùng bảo vệ cứng, Tẩy bỏ một phần vùng đó, Xóa mask xóa toàn bộ vùng bảo vệ. Thanh cỡ cọ tính theo pixel ảnh. Các lớp Ảnh, Energy, Mask và Seam có thể bật hoặc tắt để đối chiếu ảnh với dữ liệu và đường tìm được. Khi ảnh, mask hoặc hướng đổi, phiên tính cũ không còn được dùng cho đầu vào mới.

Ở vùng Diễn biến thuật toán, người dùng chọn Từng dòng lệnh và bấm Bước tiếp. Dòng nguồn, biến tạm, tiền nhiệm, bảng D và parent phải cùng phản ánh thao tác vừa hoàn thành. Cửa sổ RGB và bảng tối đa 6 × 5 chỉ giới hạn phần quan sát, không giới hạn miền DP. Với Xem DP chọn đường trên ảnh, thuật toán xử lý các ô trước điểm được chọn rồi dừng ngay trước điểm đó. Chạy lượt này và Tạm dừng lượt này điều khiển phiên; Làm lại khởi tạo lại quá trình trên đầu vào hiện tại. Các mức pixel/nhịp dùng chung tiến trình; ở mức nhanh chỉ thấy thao tác cuối của mỗi nhịp. Thanh quy trình và các bộ đếm E, D, truy vết cho biết giai đoạn đang chạy.

Ở vùng Thao tác ảnh, Xem một seam tính và hiển thị đường nhưng giữ nguyên kích thước. Xóa một seam áp dụng đường đã tìm; Thu nhỏ đến đích lặp trên ảnh mới đến chiều đích hoặc dừng khi không còn đường khả thi. Tạm dừng, Tiếp tục và Hủy điều khiển tác vụ nhiều seam; Hủy giữ ảnh đã xử lý tới thời điểm đó. Reset ảnh gốc khôi phục ảnh gốc, mask và lịch sử theo quy tắc đã nêu ở mục 5.2. Lịch sử xóa seam cho biết lượt, kích thước trước/sau, chi phí và bộ đếm; Tải PNG xuất ảnh hiện tại.

Phần so sánh gồm ảnh gốc, Seam Carving, co giãn thông thường và cắt giữa. Nó cho phép quan sát các cách thay đổi kích thước; đây không phải phép so sánh nhiều thuật toán tìm seam hoặc một đánh giá định lượng chất lượng thị giác. Luồng demo cũng cần có một trường hợp mask chặn đường hoặc đầu vào không hợp lệ để giới thiệu cách hệ thống thông báo và giữ trạng thái. Video cuối đã bổ sung công cụ quan sát và trường hợp mask chặn seam; đầu vào lỗi được kiểm tra riêng trong bộ QA.

## 6 Tường thuật quá trình xây dựng demo và sử dụng AI

### 6.1 Mục tiêu, công cụ và phương pháp làm việc

Em xây dựng demo với mục tiêu nối quyết định quy hoạch động với pixel của ảnh đang xử lý. Người xem cần thấy dữ liệu đầu vào, phép so sánh, kết quả ghi và đường được truy vết. Chương này tổng hợp yêu cầu P00–P25, development_ai_report.md và bằng chứng kiểm chứng [4]. Các prompt trong phụ lục được chuẩn hóa để rõ nhiệm vụ, ràng buộc và tiêu chí; chúng không phải nguyên văn đã gửi hoặc prompt vừa được chạy lại.

Em sử dụng Codex với GPT 6.1 Sol và GPT 6 Astra. Báo cáo không gán model cho từng giai đoạn khi chưa có metadata. React, TypeScript, Vite, Canvas và Web Worker tổ chức sản phẩm; Vitest, Python, Chrome CDP, PowerShell và npm phục vụ kiểm tra. Skill design-taste-frontend hỗ trợ UI; documents và pdf hỗ trợ tài liệu. Thuật toán seam chạy cục bộ, không gọi AI.

Em xác định yêu cầu và mở preview, thử các luồng liên quan sau mỗi lượt AI triển khai. Khi hành vi chưa đúng mục tiêu, em phản hồi để chỉnh tiếp. AI hỗ trợ phân tích, viết/sửa mã, xây QA và chạy các kiểm tra kỹ thuật. Preview của em giúp đánh giá hành vi nhìn thấy và quyết định hướng sửa; QA tự động cung cấp đối chiếu dữ liệu có thể tái lập. Hai hoạt động bổ sung nhau, không được ghi thành việc em tự chạy độc lập toàn bộ QA.

### 6.2 Phiên bản nền tảng và chuyển chế độ học sang ảnh thật

Nhóm yêu cầu khởi tạo P00 đặt phạm vi: nhập PNG/JPEG, ảnh mẫu, hai hướng seam, mask cứng, điều khiển, xuất PNG và so sánh. Lõi phải tách thành tính E, tìm seam và xóa pixel/mask; chế độ học dùng cùng logic. AI tạo dự án TypeScript, giao diện React và các kiểm thử ban đầu. Việc tách core cho phép kiểm tra input nhỏ mà không cần điều khiển UI, đồng thời duy trì một nguồn tính kết quả cho các chức năng ảnh.

Kết quả đầu có lưới năng lượng độc lập cho chế độ học, phù hợp một phần yêu cầu khởi tạo nhưng chưa đáp ứng ưu tiên trực quan trên ảnh upload. Khi preview, em nhận thấy ma trận này chưa giải thích DP đang chọn pixel nào trên tấm ảnh cụ thể. P01–P03 vì thế điều chỉnh mục tiêu thành thống nhất ảnh, RGB, mask, E, D, parent và seam. Trong bản prompt chuẩn hóa, yêu cầu này được trình bày thành ràng buộc về nguồn dữ liệu, thay cho một nhận xét chung về hình thức ma trận.

AI chuyển ImageLearningLab sang Raster hiện tại. Cửa sổ tối đa 6 × 5 pixel chỉ giới hạn vùng đọc chi tiết; DP vẫn chạy toàn ảnh. Trên preview, em đối chiếu vị trí được chọn với vùng pixel và các giá trị đang hiển thị. Bằng chứng kỹ thuật UI-07 kiểm tra RGB trùng fixture, E sẵn sàng trong khi D chưa chạy. Kết quả này xác nhận trực quan bắt đầu từ đúng input và đúng giai đoạn. Bài học là dùng chung một hàm DP vẫn chưa đủ nếu lưới minh họa dùng dữ liệu khác ảnh đang mở.

### 6.3 Đồng bộ tọa độ, zoom và vùng bảo vệ

Sau khi chuyển sang ảnh thật, vấn đề tiếp theo là tọa độ. Canvas có thể co theo bố cục, phóng to hoặc cuộn; mask lại lưu theo pixel ảnh làm việc. Preview giúp em phát hiện vùng quan sát chưa khớp và đặt yêu cầu đồng bộ cả thao tác bảo vệ. Nhóm P01–P03 được chuẩn hóa với tiêu chí chọn đúng pixel khi zoom, không chỉ bổ sung nút phóng to.

AI điều chỉnh geometry.ts để chuyển pointer trong hình chữ nhật canvas về tọa độ dữ liệu. Cỡ cọ dùng pixel ảnh; zoom không đổi RGB hoặc kích thước đầu vào DP. Seam ngang xử lý bằng chuyển vị trong lõi, nhưng UI chuyển tọa độ về ảnh vật lý. Khi ảnh, mask hoặc hướng đổi, phiên cũ bị vô hiệu hóa để reply cũ không ghi đè kết quả mới. Những lựa chọn này thống nhất cách nhìn, cách tô và dữ liệu thuật toán nhận được.

Em preview thao tác chọn pixel và bảo vệ để đối chiếu phản hồi trên ảnh. Geometry tests kiểm tra zoom/cuộn; UI-14 kiểm tra tọa độ ngang; UI-16…UI-18 kiểm tra cọ một pixel, tẩy và clear mask. Đối chiếu tự động do trợ lý thực hiện. Mọi giá trị thuộc ảnh làm việc, có thể đã giảm về cạnh dài 640 pixel. Mask sai vị trí sẽ làm DP giải bài toán khác ý người dùng.

### 6.4 Làm rõ trách nhiệm DP và chu trình xóa lặp

P04–P06 tập trung vào câu hỏi thuật toán xử lý gì trên ảnh. Yêu cầu được chuẩn hóa thành ba trách nhiệm: energyDetailAt chuẩn bị E từ RGB, DpStepper tối ưu đường theo E, removeSeam xóa pixel theo đường đã tìm. D biểu diễn tổng chi phí tới pixel, khác năng lượng riêng E. AI tổ chức nhãn, bảng quyết định và thanh quy trình theo sự phân chia này. Khi preview, em chú ý việc người xem có nhận ra giai đoạn đang chạy và dữ liệu nào vừa thay đổi hay không.

Với P07, vấn đề là UI chưa thể hiện rõ DP chạy lại khi thu nhỏ nhiều pixel. Chỉ thấy một seam rồi ảnh tiếp tục giảm dễ dẫn tới hiểu nhầm chương trình dùng mãi đường cũ. Yêu cầu chuyên môn được xác định thành chu trình: E → D/parent → điểm cuối → truy vết → giữ seam → xóa → phiên mới trên ảnh đã đổi. Kích thước, bộ đếm và lịch sử phải cùng phản ánh mỗi lượt, thay vì chỉ thông báo kết quả đích.

AI điều chỉnh workflow để thao tác ảnh dùng seam do Worker trả về và khởi tạo lại sau xóa. Em preview luồng giảm nhiều seam, đối chiếu các giai đoạn và kích thước trước/sau. QA kiểm tra byte ảnh/mask và các lượt ở cả hai hướng qua UI-22…UI-24. IMG-05 trong chương 4 có ba lượt 4 × 5 → 3 × 5 → 2 × 5 → 1 × 5; seam/cost khác nhau xác nhận bài toán được giải trên ảnh mới. E phải tính lại vì láng giềng đổi. Tối ưu một seam hiện tại không chứng minh toàn bộ chuỗi xóa tối ưu toàn cục.

### 6.5 Ưu tiên vùng DP và kiểm tra hồi quy chức năng

P08–P09 yêu cầu cải thiện thiết kế và làm nổi bật mã, bảng D, quyết định. AI bố trí ảnh/công cụ cùng vùng quan sát thuật toán; khung mã nằm gần điều khiển chạy, cửa sổ pixel nhỏ giúp đọc số. Trên màn hình nhỏ, các vùng xếp dọc. Mục đích là giảm việc người xem phải tìm dữ liệu ở nhiều khu vực khi theo dõi một bước.

Trong preview sau tái bố trí, em nhận thấy các chức năng trước đó mất hoặc khó truy cập, dẫn tới P10. Yêu cầu sửa được chuẩn hóa thành bảo toàn workflow đã chấp nhận: xem/xóa seam, đích, pause/cancel/reset, history, PNG và so sánh vẫn phải dùng được. AI khôi phục chúng trong khu tác vụ ảnh, đồng thời giữ DP là phần chính. Em rà lại các luồng liên quan trên preview, thay vì chỉ đánh giá bố cục mới.

UI-21…UI-30 kiểm tra tác vụ; UI-31 kiểm tra tràn ngang ở ba viewport. Bảng so sánh gồm ảnh gốc, Seam Carving, scale và crop, không phải benchmark nhiều thuật toán tìm seam. Thay đổi ưu tiên UI cần kiểm tra hồi quy để mục tiêu mới không làm mất chức năng cũ.

### 6.6 Sửa tương tác cọ và độ ổn định thông tin

P11 nêu hai vấn đề quan sát được: vùng DP cập nhật liên tục khi kéo cọ và khung truy vết co giãn khi chạy. Để sửa có căn cứ, yêu cầu được chuyển thành tiêu chí về commit một nét, số phiên khởi tạo và chiều cao khung. AI tách mask tạm bằng ref/canvas overlay; kết thúc nét mới commit vào state và tạo phiên mới. Nội suy pointer giúp nét liền. Khung mã/quyết định có chiều cao cố định với cuộn riêng; chế độ nhanh gộp bước thật trong nhịp.

Em preview kéo cọ và chạy thuật toán để xem thao tác và vùng thông tin có ổn định hơn không. QA UI-19 ghi nhận 40 move không mutation DOM vùng DP trong nét, kết thúc tạo một Worker mới. UI-32 lấy mẫu chiều cao mỗi 20 ms và ghi dao động 0 pixel trong workflow đo. Đây là bằng chứng DOM/kích thước, không phải phép đo toàn bộ React render hoặc FPS. Preview cũng không được dùng để kết luận cảm ứng thật hay mọi trình duyệt đã được kiểm chứng. Giải pháp xử lý trực tiếp nguồn cập nhật và bố cục.

### 6.7 Từ tô đoạn mã đến checkpoint sau thao tác thực

P12 là yêu cầu quyết định cho mức chi tiết của demo. Tô một đoạn mã theo tên giai đoạn chưa cho thấy lúc nào đọc tiền nhiệm, cập nhật best hoặc ghi parent. Yêu cầu được chuẩn hóa thành sự nhất quán giữa thao tác lõi, dòng nguồn, locals và dữ liệu vừa ghi. AI tổ chức DpStepper bằng generator executeStep; stepInstruction tiếp tục tới checkpoint sau thao tác thực. Chế độ pixel/nhanh tiêu thụ cùng generator, tiếp tục trạng thái đang dở. sourceTrace đọc core.ts thật; DecisionStep lấy trạng thái và nhánh so sánh, không tìm min riêng để dựng quyết định trên UI.

Trong hoàn thiện theo P13, các sai lệch về thời điểm xuất hiện dữ liệu được xử lý: best/chosen từng hiện trước khai báo; D và parent bị gộp thời điểm; Infinity khởi tạo bị hiểu như kết luận bất khả thi. AI sửa checkpoint và cờ ghi. Seek được sửa để dừng trước pixel đích; tracePublished tránh lặp pixel truy vết khi chuyển chế độ. Tác vụ toàn ảnh dùng 4096 pixel/nhịp, còn E giữ sẵn để quan sát trước DP. Các sửa đổi này giữ việc chạy và dữ liệu quan sát cùng một tiến trình.

Em preview luồng từng bước để đối chiếu dòng sáng, tiền nhiệm và thay đổi của bảng. Kiểm thử execution, decision, learningSession, sourceTrace cùng UI-09…UI-14 xác nhận trạng thái và thứ tự. Ví dụ IMG-05 tại (2,2) ghi D = 697.3 trước khi parent được ghi; bước tiếp mới lưu (3,1). Chi tiết này là bằng chứng nối mã với dữ liệu, khác việc chỉ kiểm tra seam cuối. Cơ chế là instrumentation các thao tác DP, không phải debugger mọi câu lệnh. Chế độ nhanh hiển thị thao tác cuối nhịp; E và xóa seam không có cùng mức checkpoint.

### 6.8 Thiết kế QA và xử lý lỗi trong quá trình kiểm chứng

Sau các yêu cầu đối chiếu và tường thuật, em giao nhiệm vụ chuẩn hóa testcase, thực nghiệm và kết quả đánh giá. AI tạo 26 dataset có seed/hash, oracle Python, runner dùng source TypeScript và harness Chrome. Ca nhỏ so với vét cạn độc lập; ca lớn so với implementation riêng cùng recurrence, thêm bất biến/biến đổi. Kiểm tra toàn E/D/parent, seam/cost và byte sau xóa giúp phát hiện sai lệch không hiện trong kết quả tổng.

QA phát hiện DEF-01: notice rescale có text nhưng ẩn trong details đóng. Kiểm tra ban đầu chỉ tìm text chưa xác nhận khả năng nhìn thấy; tiêu chí đổi sang visibility, app đưa notice ra ngoài và UI-05 chạy lại. ENV-01 là Vite watcher bị gián đoạn do file tải/chép khóa trên Windows. Tải tạm ngoài workspace và bỏ qua artifact giúp chạy lại; log đầu 30/33 được giữ, UI chốt 33/33. Lỗi selector hoặc Infinity qua JSON thuộc script QA được sửa riêng, không quy thành lỗi DP.

Em dùng preview để rà các workflow liên quan và dùng QA đã lưu làm căn cứ kỹ thuật bổ sung. Mốc 06/10/2026 ghi 37/37 Vitest, 97/97 mục runner, 33/33 UI, typecheck/build PASS [5]. 97 mục không phải 97 ảnh và không có nghĩa coverage 100%. Lượt biên tập báo cáo không tự tạo một mốc kiểm thử mới. MAN-01…MAN-04 chưa chạy. Việc lưu lỗi trước/sau giúp kiểm tra cả sản phẩm lẫn tính phù hợp của công cụ đánh giá.

### 6.9 Hoàn thiện thuyết minh, video và tài liệu nộp

P16–P19 điều chỉnh phần trình bày từ tài liệu chuẩn bị sang lời nói giải thích DP. Em yêu cầu nội dung có trạng thái, truy hồi, ví dụ và chu trình thực, dễ chuyển TTS. AI viết theo IMG-05, phân biệt E/DP/xóa và quyết định tại (2,2). Sau khi em bổ sung WAV, P20 yêu cầu ghi thao tác UI đồng bộ âm thanh để tạo MP4.

Ở mốc soạn báo cáo trước, video dài 198,67 giây tập trung DP và bắt đầu khi ảnh đã mở. Nó chưa bao quát đầy đủ chức năng. Đối chiếu P21–P23 với REQUIRES.md làm rõ phạm vi trình diễn cần hoàn thiện; đề không bắt buộc năm phút. P22 yêu cầu Word có thể chỉnh sửa. Bản nguồn và PDF sau đó được đồng bộ; video hiện hành được trình bày ở mục 8.7.

P24–P25 xác định tường thuật xây dựng demo là trọng tâm, yêu cầu bổ sung báo cáo và lời nói đầy đủ 10–12 phút. Các nội dung được nối theo vấn đề, quyết định, triển khai, preview và bằng chứng. Lượt chuẩn hóa prompt này tiếp tục chỉnh cách trình bày yêu cầu, không phải chạy lại các prompt đã biên tập. Ở mốc đó, lời mới được chuẩn bị cho lần chuyển giọng tiếp theo; phiên video hiện hành được cập nhật ở mục 8.7. Soạn lời, chuyển giọng và ghi UI cần được kiểm tra đồng bộ ở từng công đoạn.

### 6.10 Đối chiếu yêu cầu với kết quả và bài học

**Bảng 14. Nhóm yêu cầu, kết quả và hoạt động kiểm chứng**

| Nhóm yêu cầu | Kết quả và điều chỉnh | Bằng chứng kiểm chứng |
| --- | --- | --- |
| P00 | Lõi, UI và lưới học nền tảng | Core tests, source và tài liệu. |
| P01–P03 | Raster thật; tọa độ và zoom thống nhất | UI-07/UI-14/UI-16…18; geometry tests. |
| P04–P07 | Tách E/DP/xóa; lặp trên ảnh mới | UI-22…24; IMG-05 và hash ảnh/mask. |
| P08–P10 | UI ưu tiên DP, bảo toàn tác vụ ảnh | Preview workflow; UI-21…31. |
| P11 | Commit cuối nét; khung thông tin ổn định | UI-19/UI-32; giới hạn đo DOM. |
| P12–P13 | Checkpoint và quyết định đúng thời điểm | Preview từng bước; execution/decision tests; UI-09…14. |
| Yêu cầu QA | Dataset, oracle, log lỗi và kiểm tra lại | 97/97, 33/33; DEF-01/ENV-01. |
| P14–P15, P22–P25 | Tường thuật, report nguồn/PDF, đối chiếu đề | Ví dụ 20 ô/428 checkpoint; tài liệu đã xuất. |
| P16–P21 | Lời DP, WAV và MP4 thao tác UI | Video bản trước; bản mới xem mục 8.7.. |

Phụ lục prompt chuẩn hóa ánh xạ P00–P25 tới mục đích yêu cầu và kết quả đã có, không thay thế lịch sử thực thi. Em xác định hành vi cần thấy, preview sau triển khai, phản hồi sai lệch rồi đối chiếu bằng kiểm tra phù hợp. Dữ liệu và thời điểm ghi phải đúng, workflow dùng đúng phiên, thay UI phải bảo toàn chức năng. Phần tiếp theo trình bày thiết kế thực nghiệm và phạm vi kết luận từ những bằng chứng ấy.

## 7 Thiết kế thực nghiệm

### 7.1 Câu hỏi và tiêu chí đánh giá

Thực nghiệm trả lời bốn câu hỏi: seam có tối ưu và hợp lệ không; D/parent và thao tác UI có cùng trạng thái thực không; xóa lặp có cập nhật pixel/mask và chạy lại không; chi phí thời gian của từng công đoạn tăng ra sao trên nhóm dữ liệu xác định. PASS chỉ áp dụng cho ca và tiêu chí đã chạy.

- Đúng thuật toán: đối chiếu toàn bộ E/D/parent, cost và seam; kiểm tra độ dài, miền chỉ số, liên thông, tránh mask và tổng E.

- Đúng dữ liệu mới: đối chiếu RGBA/mask SHA-256 sau xóa và seam/cost các lượt sau.

- Đúng trạng thái quan sát: chưa ghi không hiện như đã ghi; D/parent đúng thứ tự; tọa độ ngang vật lý; reply cũ không được áp dụng.

- Khả năng thao tác: cọ/zoom, pause/resume/cancel/reset, PNG, bố cục và kích thước section theo tiêu chí tự động.

### 7.2 Cách xây dựng dữ liệu

Bộ sinh qa/generate.py dùng LCG uint32: state = 1664525 × state + 1013904223 modulo 2³²; byte = state >> 24. Seed, kích thước, pattern, mask và hash nằm trong testcases/manifest.json. Dữ liệu vật chất hóa gồm RGBA, mask, PNG/JPEG, oracle và kết quả kỳ vọng; không phụ thuộc ảnh tải từ Internet.

**Bảng 15. Phân nhóm dữ liệu thử nghiệm**

| Nhóm | Số dataset | Mục đích |
| --- | --- | --- |
| DP-01…DP-06 | 6 | E quy định: hòa, đường chéo, corridor, barrier, full mask. |
| IMG-01…IMG-16 | 16 | RGB thật: 1 pixel, 1 hàng/cột, gradient, noise, alpha, checker, stripe và mask. |
| PERF-32/64/128/256 | 4 | Noise cùng công thức, không mask, kích thước vuông để đo DP. |
| File UI bổ sung | 5 file | JPEG, ảnh lớn rescale, TXT, PNG hỏng, PNG vượt 12 MiB. |

Có 26 dataset, mỗi dataset kiểm tra hai hướng thành 52 ca hướng. Kích thước thuật toán từ 1 × 1 đến 640 × 640; ảnh upload 800 × 600 kiểm tra bước giảm về 640 × 480. Ca DP-* nhận E trực tiếp, PNG đi kèm không biểu diễn E quy định và không dùng làm ví dụ upload. Ca IMG-* tính E từ RGB; IMG-05 được chọn làm ví dụ trong báo cáo.

Mask trong runner được nạp trực tiếp từ fixture. Các ảnh mask PNG chỉ phục vụ đối chiếu hoặc tô thủ công. Bộ dữ liệu có các trường hợp cấm mọi đường, chặn hàng/cột và corridor; trường hợp sai gồm mảng không đúng chiều, seam không liên thông, tọa độ vượt miền hoặc không nguyên, seam qua mask và xóa cột cuối.

### 7.3 Oracle và sai số

qa/reference.py cài độc lập bằng Python, không import source ứng dụng. Với 16 dataset nhỏ không quá 6 × 6, mỗi hướng liệt kê mọi đường hợp lệ và lấy cost nhỏ nhất; phá hòa theo thứ tự từ điểm cuối trở ngược để khớp quy tắc core. Với 10 dataset lớn, oracle dùng cùng recurrence nhưng implementation riêng; đây không phải một thuật toán độc lập khác.

Oracle nén lưu E vật lý, D theo hướng và parent. Runner kiểm tra 20N byte sau giải nén: N float64 E, N float64 D và N int32 parent theo little endian. So sánh seam/parent chính xác; E/D/cost có tolerance 10⁻⁸ + |expected| × 10⁻¹². Infinity được so theo trạng thái không hữu hạn thích hợp. Ảnh và mask sau xóa được so hash byte, không so PNG nén.

Năm kiểm tra biến đổi gồm cộng một hằng số vào E, nhân E với hệ số dương, chuyển vị tương đương, đổi alpha không đổi E và thêm mask không làm giảm cost tối ưu nếu còn đường. Các kiểm tra này bổ sung oracle lớn và không được coi là chứng minh đầy đủ mọi dữ liệu.

### 7.4 Phương pháp đo thời gian

qa/run.mjs bundle source TypeScript thật trong bộ nhớ qua Vite và đo bằng performance.now trên Node. Mỗi cấu hình lõi có 2 warm-up bị loại và 7 mẫu tuần tự. Thời gian đọc dữ liệu/oracle ngoài khoảng đo. Các mốc gồm tính E, chuyển vị, cấp phát, điền D, chọn điểm cuối, truy vết, xóa và tổng. Có 12 cấu hình: 6 kích thước × 2 hướng.

Median là mẫu giữa; p95 dùng nearest rank nên với 7 mẫu bằng max. Benchmark được chạy riêng, không đồng thời build hoặc QA browser. Ngoài lõi, 3 cấu hình LearningSession chạy dọc 4096 pixel mỗi nhịp, 1 warm-up và 5 mẫu, gồm snapshot. Chúng chưa gồm truyền Worker, lịch 32/220 ms, React, Canvas, thời gian đọc của người dùng hoặc FPS.

### 7.5 QA giao diện và khả năng tái lập

qa/browser.py chạy trên Chrome riêng qua CDP, dùng input ảnh thực và thu batch Worker thực để đối chiếu. Script ghi từng ID, expected, observed, status, thời gian và ảnh chụp. Instrumentation chỉ nằm trong tab QA để quan sát message; không sửa source ứng dụng hoặc thay dữ liệu thuật toán.

Kết quả lưu fingerprint source, manifest, harness và input UI. qa/report.py xác nhận fingerprint còn khớp trước khi tổng hợp. Log đầu thất bại do môi trường được lưu cùng bản kiểm tra lại, không bị xóa khỏi lịch sử. Kế hoạch chi tiết và danh mục có trong docs/testing/test_plan.md, docs/testing/testcase_catalog.md, hướng dẫn chạy lại tại qa/README.md [5].

```text
npm.cmd ci
python -m pip install -r qa/requirements.txt
npm.cmd run qa:data       # tùy chọn nếu dùng dữ liệu đã bàn giao
npm.cmd run qa:gates
npm.cmd run qa:run        # chạy riêng khi đo benchmark
# Mở Vite và Chrome QA theo qa/README.md
npm.cmd run qa:browser
npm.cmd run qa:report
```

Bộ QA kiểm tra tự động trong phạm vi xác định; các mục MAN-01 cảm ứng thật, MAN-02 Firefox/Safari, MAN-03 khả năng người dùng giải thích DP và MAN-04 ảnh thực/đánh giá chất lượng thị giác được ghi NOT_RUN. Không dùng ca tự động thay cho những đánh giá này.

## 8 Kết quả và đánh giá

### 8.1 Môi trường và mốc đo

**Bảng 16. Môi trường kiểm tra lại ngày 16 tháng 10 năm 2026**

| Thành phần | Ghi nhận |
| --- | --- |
| Mốc correctness và benchmark | 2026-10-16T15:57:04.650Z |
| Mốc UI | 2026-10-16T15:54:41Z |
| OS | Windows_NT 10.0.26300 / x64 |
| CPU | Intel(R) Core(TM) Ultra 7 255H |
| CPU logic và RAM | 16; 31.37 GiB |
| Node | v24.21.0 |
| Python và Chrome | 3.12.14; Chrome/155.0.8059.40 |
| Viewport | 1440 × 1000; 1024 × 1000; 390 × 1000; DPR 1 |

### 8.2 Kết quả tính đúng đắn và workflow

**Bảng 17. Kết quả thực tế và cách đếm**

| Nhóm | Qua / tổng | Không qua |
| --- | --- | --- |
| Vitest hồi quy | 37/37 | 0 |
| 52 ca hướng trên 26 dataset | 52/52 | 0 |
| Đầu vào lõi sai | 9/9 | 0 |
| Kiểm tra biến đổi | 5/5 | 0 |
| Integrity dataset và file UI | 31/31 | 0 |
| Tổng runner dữ liệu | 97/97 | 0 |
| UI Chrome | 34/34 | 0 |
| MAN-01…MAN-04 | NOT_RUN | Chưa kết luận |

Kiểm tra lại ngày 16/10/2026: typecheck, 37/37 unit test, production build, 97/97 mục dữ liệu và 34/34 ca Chrome UI đều đạt. UI-34 kiểm tra dịch cửa sổ khi DP dừng và theo pixel khi có bước mới. Kết quả không đại diện source coverage 100% hoặc khảo sát người dùng.

Đối chiếu kiểm tra mọi E/D/parent của 52 ca; các ca IMG có tới ba lượt xóa ở cả hai hướng, cùng seam/cost và hash RGBA/mask. Unit test bao gồm các lưới nhỏ vét cạn và thời điểm thực thi; UI kiểm tra D ghi trước parent, chuyển chế độ, tọa độ ngang, cọ, input thay đổi và nhiều lượt xóa. Ví dụ IMG-05 đã được kiểm tra lại riêng trong lượt soạn báo cáo, lưu bằng chứng docs/assets/demo-validation.json.

### 8.3 Số đo thời gian lõi

**Bảng 18. Median và p95 từ bảy mẫu sau warm up**

| Dataset | Hướng | Pixel | Điền D ms | Tổng median ms | Tổng p95 ms |
| --- | --- | --- | --- | --- | --- |
| PERF-32 | Dọc | 1,024 | 0.271 | 0.318 | 0.732 |
| PERF-32 | Ngang | 1,024 | 0.251 | 0.372 | 0.584 |
| PERF-64 | Dọc | 4,096 | 0.839 | 1.016 | 2.010 |
| PERF-64 | Ngang | 4,096 | 0.619 | 0.996 | 1.383 |
| PERF-128 | Dọc | 16,384 | 2.609 | 3.191 | 5.197 |
| PERF-128 | Ngang | 16,384 | 2.597 | 4.342 | 6.462 |
| PERF-256 | Dọc | 65,536 | 10.334 | 12.397 | 13.797 |
| PERF-256 | Ngang | 65,536 | 9.930 | 16.040 | 20.727 |
| IMG-15 | Dọc | 256,000 | 41.832 | 54.316 | 56.981 |
| IMG-15 | Ngang | 256,000 | 43.739 | 72.742 | 95.776 |
| IMG-16 | Dọc | 409,600 | 77.009 | 102.676 | 116.897 |
| IMG-16 | Ngang | 409,600 | 70.146 | 112.751 | 131.279 |

![Hình 8. Thời gian điền D trên nhóm PERF cùng pattern và không mask](../assets/dp-timing.png)

Từ 32 × 32 đến 256 × 256, thời gian DP tăng cùng quy mô pixel; kết quả phù hợp phân tích mỗi ô xét số tiền nhiệm hữu hạn cố định, nhưng một máy và một nhóm dữ liệu chưa tự chứng minh độ phức tạp. IMG-15 có mask và pattern khác, nên không ghép trực tiếp vào đường tăng của nhóm PERF. Hướng ngang thêm chuyển vị và sao chép; JIT, GC và hệ điều hành khiến mẫu biến thiên.

**Bảng 19. Chi phí phiên trực quan chạy nhanh chưa gồm UI**

| Dataset | Kích thước | Mẫu sau warm up | Median LearningSession ms |
| --- | --- | --- | --- |
| PERF-64 | 64 × 64 | 5 | 3.255 |
| PERF-256 | 256 × 256 | 5 | 48.357 |
| IMG-15 | 640 × 400 | 5 | 175.738 |

LearningSession cao hơn lõi vì có sự kiện và snapshot để quan sát. Các số đo không phải độ trễ phản hồi UI hoặc tốc độ khung hình; không cộng lịch chờ trình diễn vào thời gian thuật toán. Mẫu thô, min, max và các mốc chi tiết có trong qa/results/benchmark.json và benchmark.csv [5].

### 8.4 Trực quan và UX trong phạm vi đã kiểm tra

UI-07 xác nhận RGB thật và không điền sẵn D. UI-09…UI-14 kiểm tra checkpoint, tiền nhiệm, seek, pause theo dòng, đổi tốc độ và tọa độ ngang. UI-16…UI-19 kiểm tra cọ/tẩy/clear và số lần tạo phiên trong nét. UI-22…UI-24 so byte RGB sau xóa; UI-26…UI-28 kiểm tra pause/resume/cancel/reset, bỏ reply cũ. UI-29 tải PNG thật và xác nhận signature, kích thước, hash. UI-30 kiểm tra kết quả so sánh cùng kích thước đích.

UI-31 không phát hiện tràn ngang ở ba viewport. UI-32 lấy mẫu section mỗi 20 ms và ghi độ dao động 0 pixel trong workflow đã chạy. Không có exception của ứng dụng ở lượt Chrome chốt. Các kết quả này xác nhận tiêu chí kỹ thuật tương ứng; mức dễ hiểu, thuận tiện và accessibility cần đánh giá người dùng hoặc kiểm tra chuyên biệt thêm.

### 8.5 Lỗi và kiểm tra lại

**Bảng 20. Lỗi có bằng chứng trước sửa và sau kiểm tra lại**

| ID | Phân loại và hiện tượng | Xử lý và kết quả |
| --- | --- | --- |
| DEF-01 | UI Medium; notice rescale nằm trong details đóng. | Đưa ra ngoài details; UI-05 kiểm tra visibility; FIXED_VERIFIED. |
| ENV-01 | QA Medium; watcher EBUSY khi file tải/chép bị khóa. | Tải tạm ngoài workspace; ignore artifact; chạy lại UI 33/33. |

qa/results/rescale-before.json và DEF-01-before.png lưu lỗi hiển thị trước sửa; UI-05 và rescale-after.json xác nhận thông báo thấy được. ui-first-attempt.json lưu lượt 30/33 bị server dừng sau tải PNG; vite-first-error.log lưu lỗi môi trường. Báo cáo dùng ui.json của lượt kiểm tra lại, không biến các lỗi môi trường thành lỗi DP.

### 8.6 Hạn chế và hướng phát triển

- Chỉ đo trên một máy Windows và Chrome headless; chưa kiểm tra Firefox/Safari hoặc cảm ứng thật.

- Chưa đo FPS, peak memory, code coverage; chưa stress hàng trăm seam hoặc khảo sát người dùng.

- Dữ liệu tổng hợp từ 1 × 1 đến 640 × 640; chưa có corpus ảnh thực đa dạng màu, EXIF, khuôn mặt và đường thẳng để đánh giá chất lượng.

- Ảnh làm việc bị giới hạn 640 pixel cạnh dài; số liệu trực quan thuộc ảnh đã chuẩn bị.

- Chế độ nhanh hiện thao tác cuối nhịp; chuẩn bị E và xóa seam chưa có checkpoint chi tiết như DP.

- Tối ưu từng seam không bảo đảm chuỗi xóa tối ưu toàn cục; gradient và mask không thay thế phân tích ngữ nghĩa.

Hướng phát triển phù hợp mục tiêu là đánh giá người dùng có đọc đúng D/parent và giải thích quyết định không, mở rộng kiểm tra cảm ứng/accessibility và thêm lưu hoặc phát lại phiên thực thi có fingerprint. Forward energy hoặc so sánh chiến lược lựa chọn seam có thể tạo thêm câu hỏi thuật toán, nhưng chưa được triển khai hoặc thực nghiệm trong bản này.

### 8.7 Phạm vi video và tài liệu trình bày hiện có

Video hiện hành là media/video_demo.mp4, dài 790,20 giây, khoảng 13 phút 10 giây. File H.264 có kích thước 1600 × 1200, tốc độ 30 khung hình/giây và âm thanh AAC. Toàn bộ 61 đoạn dùng cùng giọng tiếng Việt Hải Đăng, tổng hợp cục bộ trên CPU; lời đọc không gửi tới dịch vụ TTS. Thời lượng, mốc nội dung và SHA-256 được ghi trong docs/reference/video_demo.json. File âm thanh rời, model và công cụ dựng phim không thuộc bộ bàn giao.

Video minh họa nhập ảnh, Energy, bảng D, quyết định tại (2,2), ghi D trước parent, chọn điểm cuối, truy vết, xóa seam, chạy lại, hướng ngang, lịch sử, xuất PNG và so sánh. Có thao tác Cọ vẽ, Tẩy, Xóa mask; đối chiếu bảo vệ pixel, giữ màu và mask sau xóa, trường hợp không có seam. Sáu đoạn ghi thao tác thật bổ sung ảnh mẫu, zoom/vừa khung, cỡ cọ, lớp hiển thị, cửa sổ RGB/D, tốc độ chạy, biến lõi, Hủy và Reset. Đoạn xử lý nhiều seam được tua nhanh có nhãn; các checkpoint bảo vệ và bảng giải thích DP được giữ để đọc, không trình bày như một lần quay liên tục.

Lời đọc gốc gồm 55 đoạn theo bản Markdown người thực hiện đã chỉnh; sáu đoạn bổ sung công cụ dùng cùng giọng Việt cục bộ. Phần DP giải thích bài toán con, năng lượng E, chi phí tích lũy D, parent, công thức truy hồi, tính đúng và độ phức tạp. Khi rà video đã phát hiện cửa sổ quan sát tự trở về pixel cũ khi người dùng đổi vùng lúc DP dừng; effect chỉ theo sự kiện thuật toán mới được sửa và có ca UI-34 kiểm tra hồi quy. Các đoạn bổ sung đã được ghi lại sau sửa. Kiểm tra giải mã hình/âm thanh và rà checkpoint không thay thế đánh giá mức độ dễ hiểu của người xem; chưa có khảo sát người dùng.

## 9 Kết luận và đối chiếu yêu cầu

Đồ án ứng dụng DP để tìm seam năng lượng tối thiểu trên ảnh hiện tại, cho phép nhập dữ liệu, quan sát quá trình và xem kết quả. E là đầu vào được chuẩn bị từ RGB; DP tính D, lưu parent, chọn điểm cuối và truy vết; thao tác xóa làm đổi ảnh và dẫn tới một phiên mới. Ví dụ IMG-05 thống nhất RGB, E, 20 trạng thái DP, quyết định tại (2,2), seam cuối và dữ liệu sau xóa với demo.

Nội dung trọng tâm của báo cáo là quá trình xây dựng demo trong chương 6. Các giai đoạn cho thấy yêu cầu được cụ thể hóa qua phản hồi: từ lưới riêng sang ảnh thật, từ kết quả cuối sang từng quyết định, từ tô đoạn mã sang checkpoint thực thi, cùng việc giữ chức năng, sửa UX và kiểm chứng bằng dữ liệu. Vai trò của em và trợ lý được phân biệt; kết quả tự động được giới hạn theo những ca đã chạy.

**Bảng 21. Đối chiếu đầy đủ yêu cầu học phần với sản phẩm và trạng thái**

| Yêu cầu | Nội dung và bằng chứng |
| --- | --- |
| Nhập dữ liệu, theo dõi từng bước, xem output | Chương 2, 4, 5; UI input, checkpoint DP và kết quả seam/ảnh. |
| Bìa và mục lục | Bìa giữ thông tin sinh viên; ngày hoàn thiện 16/10/2026. Mục lục cập nhật khi xuất PDF. |
| Lý do thực sự chọn đề tài, nguồn gốc và ứng dụng | Mục 1.1–1.2; lý do lựa chọn dựa trên sự phù hợp của DP với Seam Carving, nguồn gốc và ứng dụng có tài liệu tham khảo [1–2]. |
| Phát biểu, input/output, ràng buộc, ví dụ | Chương 2; ảnh/mask/hướng, miền kích thước và các output IMG-05. |
| Cấu trúc dữ liệu, ý tưởng, thuật toán, độ phức tạp, nguồn tham khảo | Chương 3 và tài liệu tham khảo; đối chiếu src/core.ts. |
| Ví dụ đủ chi tiết và khớp demo | Chương 4; 20 ô, 428 checkpoint; example.json và demo-validation.json. |
| Tường thuật thiết kế và hoàn thiện từng chức năng | Chương 6; yêu cầu, kết quả đầu, phản hồi, quyết định sửa và bằng chứng kiểm chứng. |
| Công cụ AI, công đoạn, prompt, kết quả, vấn đề và vai trò sinh viên | Chương 6, phụ lục B và ai_prompt_log.md; nêu model, prompt đã chuẩn hóa, preview của sinh viên và kiểm thử của trợ lý. |
| Thiết kế testcase và thực nghiệm | Chương 7, manifest, test_plan.md và testcase_catalog.md; seed, kích thước, biên, oracle và cách đo. |
| Đánh giá kết quả, thời gian, trực quan, hạn chế và hướng phát triển | Chương 8; kết quả QA đã lưu, các mục NOT_RUN và giới hạn benchmark. |
| Source code, video, testcase và report nguồn/PDF | Đủ bốn thư mục bàn giao; source chạy sau npm ci, video cuối, một bộ testcase và Word/PDF đồng bộ. ZIP kiểm tra không quá 400 MB. |
| Video giới thiệu đầy đủ hệ thống | Video 13 phút 10 giây, 61 đoạn; DP, bảo vệ và các công cụ quan sát. Mốc nội dung trong docs/reference/video_demo.json. |

### 9.1 Tổ chức sản phẩm bàn giao

Bộ bàn giao gồm một thư mục cha và bốn thư mục con: Source_code, Video_demo, Testcase và Report. Source_code chứa toàn bộ mã ứng dụng, unit test, công cụ QA, tài liệu và file khai báo dependency; cài dependency bằng npm ci. Video_demo chứa MP4 cuối; Testcase chứa một bản dữ liệu duy nhất cùng expected và manifest; Report chứa Word, PDF và nội dung Markdown đồng bộ. Công cụ QA trong source tự tìm dữ liệu ở Testcase/testcases bên cạnh. Không cần model hay công cụ tạo giọng để chạy hệ thống.

Ngày 16/10/2026, trợ lý chốt bản bàn giao bằng danh sách file cho phép, loại công cụ dựng phim, MP3 rời, clip nháp, cache, model và khung hình trung gian. File sản xuất được giữ cục bộ và bỏ theo dõi khỏi Git. Manifest của bộ bàn giao ghi dung lượng và SHA-256 từng file; công cụ đóng gói kiểm tra cả thư mục và ZIP không quá 400.000.000 byte, rà liên kết và kiểm tra CRC/hash sau nén. Bộ source giải nén được dùng để chạy lại cài dependency, typecheck, unit test và build. Nếu nộp qua link, cần cấp quyền tải toàn bộ sản phẩm và kiểm tra phiên chưa đăng nhập trước hạn; liên kết Vercel chỉ cung cấp demo chạy trực tuyến.

### 9.2 Mức đầu tư và phần phát triển đã triển khai

Mức đầu tư thể hiện qua dữ liệu quan sát lấy từ thuật toán thật, ví dụ kiểm chứng tới từng ô và từng thao tác, bộ testcase có nhiều nhóm và hồ sơ lỗi trước/sau sửa. Khả năng tương tác được phát triển bằng mask cứng, zoom, chọn điểm quan sát, hai hướng seam, nhiều chế độ chạy, điều khiển phiên, lịch sử và so sánh cách thay đổi kích thước. Những chức năng này phục vụ việc giải thích quyết định thuật toán, thay vì chỉ xuất ảnh cuối.

Các ý tưởng ở mục 8.6 là hướng phát triển, chưa được triển khai hoặc thực nghiệm. Báo cáo không tự quy đổi kết quả thành điểm số hay tỷ lệ hoàn thành chính thức. Những việc còn thiếu được giữ rõ trạng thái để phần nộp và phần bảo vệ thống nhất với hệ thống thực tế.


## Phụ lục A Danh mục dữ liệu và bằng chứng

**Bảng 22. Danh mục đủ 26 dataset**

| ID | W × H | Pattern | Mask |
| --- | --- | --- | --- |
| DP-01 | 3 × 3 | gradient | none |
| DP-02 | 4 × 4 | gradient | none |
| DP-03 | 3 × 3 | gradient | none |
| DP-04 | 5 × 5 | gradient | corridor |
| DP-05 | 4 × 4 | gradient | row |
| DP-06 | 4 × 4 | gradient | full |
| IMG-01 | 1 × 1 | uniform | none |
| IMG-02 | 1 × 5 | gradient | none |
| IMG-03 | 5 × 1 | gradient | none |
| IMG-04 | 3 × 3 | gradient | none |
| IMG-05 | 4 × 5 | noise | none |
| IMG-06 | 5 × 4 | alpha | none |
| IMG-07 | 5 × 5 | object | center |
| IMG-08 | 4 × 4 | noise | row |
| IMG-09 | 4 × 4 | noise | column |
| IMG-10 | 3 × 3 | noise | full |
| IMG-11 | 16 × 12 | checker | none |
| IMG-12 | 64 × 48 | stripes | none |
| IMG-13 | 128 × 96 | object | center |
| IMG-14 | 256 × 192 | noise | none |
| IMG-15 | 640 × 400 | 5 | 175.738 |
| IMG-16 | 640 × 640 | noise | none |
| PERF-32 | 32 × 32 | noise | none |
| PERF-64 | 64 × 64 | 5 | 3.255 |
| PERF-128 | 128 × 128 | noise | none |
| PERF-256 | 256 × 256 | 5 | 48.357 |

Danh mục từng ca UI, đầu vào sai, expected và kết quả nằm trong docs/testing/testcase_catalog.md và qa/results/ui.json. Các path dưới đây tương đối từ thư mục dự án, có trong bộ source bàn giao.

**Bảng 23. Bằng chứng dùng trong báo cáo**

| Đường dẫn | Vai trò |
| --- | --- |
| testcases/manifest.json | Seed, kích thước và SHA-256 đầu vào. |
| testcases/expected/IMG-05.json | Cost/seam hai hướng và hash các lượt xóa. |
| docs/assets/example.json | 20 ô, 428 checkpoint core và biến thể mask. |
| docs/assets/demo-validation.json | RGB browser, checkpoint D và hash sau xóa. |
| qa/results/correctness.json | 97 mục kiểm tra dữ liệu. |
| qa/results/benchmark.json và .csv | Mẫu thô và thống kê công đoạn. |
| qa/results/ui.json và screenshots | 34 ca UI và bằng chứng hình; có ca hồi quy UI-34. |
| qa/results/gates.json và unit.json | Typecheck, 37 Vitest và build. |
| docs/development/development_ai_report.md | Tường thuật lịch sử trước chuẩn hóa QA; mốc lịch sử được giữ riêng. |
| docs/development/ai_prompt_log.md | Prompt đã chuẩn hóa từ các nhóm yêu cầu P00–P25; kết quả thuộc các lượt triển khai đã có. |
| docs/reference/REQUIRES.md | Đề và tiêu chí của giảng viên. |
| media/video_demo.mp4 | Video cuối 790,20 giây, đủ hình và voice tiếng Việt. |
| docs/reference/video_demo.json | Mốc chức năng, thời lượng, codec và SHA-256 video cuối. |
| docs/testing/final_acceptance.json | Kiểm tra bộ bàn giao, source, testcase, video và báo cáo. |
| testcases/ và qa/README.md | Dữ liệu và hướng dẫn QA; ZIP tổng hợp chỉ tạo tùy chọn bằng qa/report.py --bundle. |

SHA-256 ảnh PNG IMG-05: 5ee9a9d6cfb490e588f3b9f93dd38e38ad13b5c4850c57bf3240939f42d5b570

SHA-256 core.ts ở mốc ví dụ: 8741ad1a017b4f8823f62031d453df4a95b00c75f9b9a9d0a29f3c5e161a3e58

## Phụ lục B Prompt tiêu biểu đã chuẩn hóa

Các prompt dưới đây được biên tập từ yêu cầu đã trao đổi để làm rõ vai trò, nhiệm vụ, ràng buộc và tiêu chí kiểm tra. Đây là bản chuẩn hóa, không phải nguyên văn đã gửi. Kết quả trong chương 6 thuộc quá trình triển khai và kiểm chứng đã có; không phải lần chạy mới của các prompt này. Mã P giữ liên hệ với nhóm yêu cầu gốc trong ai_prompt_log.md.

### Khởi tạo P00

**Vai trò:** Kỹ sư phần mềm phụ trách demo thuật toán CS112. **Nhiệm vụ:** Xây dựng ứng dụng Seam Carving bằng React, TypeScript, Vite và Canvas, xử lý trong trình duyệt; cho phép nhập PNG/JPEG hoặc ảnh mẫu, tìm seam hai hướng, bảo vệ vùng ảnh, xem và xóa seam, thu nhỏ, xuất PNG và so sánh. **Ràng buộc:** Tách lõi khỏi UI; dữ liệu minh họa phải xuất phát từ thuật toán thực. **Kiểm tra:** Đối chiếu input, trạng thái từng bước, seam và ảnh sau xóa; cung cấp hướng dẫn chạy và kiểm thử.

### Đồng bộ dữ liệu P01 đến P03

**Vai trò:** Kỹ sư trực quan hóa dữ liệu ảnh. **Nhiệm vụ:** Chuyển chế độ học sang RGB, mask, E, D và parent của ảnh làm việc hiện tại; bổ sung zoom và ánh xạ tọa độ cọ. **Ràng buộc:** Cửa sổ pixel chỉ giới hạn vùng quan sát, không thay bài toán bằng ma trận riêng; zoom không đổi dữ liệu ảnh. **Kiểm tra:** Pixel được chọn và vùng bảo vệ khớp ảnh khi zoom/cuộn; đầu vào E sẵn sàng nhưng D chưa chạy.

### Chu trình thu nhỏ P04 đến P07

**Vai trò:** Kỹ sư thuật toán và thiết kế workflow. **Nhiệm vụ:** Phân biệt chuẩn bị năng lượng, DP tìm seam và thao tác xóa. Thể hiện từng lượt chuẩn bị E, điền D/parent, chọn điểm cuối, truy vết, giữ seam, xóa rồi tạo phiên trên ảnh mới. **Ràng buộc:** Dữ liệu sau xóa phải trở thành đầu vào lượt tiếp theo. **Kiểm tra:** Mỗi lượt giảm đúng một pixel theo hướng chọn; mask cập nhật cùng ảnh; seam và chi phí được tính lại.

### Bố cục và hồi quy P08 đến P10

**Vai trò:** Kỹ sư frontend phụ trách giao diện học thuật. **Nhiệm vụ:** Tổ chức bố cục để ảnh, điều khiển, dòng mã và quyết định DP dễ theo dõi; áp dụng hướng dẫn thiết kế đã yêu cầu. **Ràng buộc:** Giữ đầy đủ tác vụ ảnh hiện có khi đổi bố cục. **Kiểm tra:** Preview các workflow xem/xóa seam, thu nhỏ, tạm dừng, hủy, reset, lịch sử, xuất PNG và so sánh; kiểm tra bố cục tại các viewport đã dùng.

### Tương tác cọ và khung thông tin P11

**Vai trò:** Kỹ sư frontend phụ trách tương tác Canvas. **Nhiệm vụ:** Tách nét cọ tạm khỏi cập nhật phiên DP; giữ khung mã và truy vết ổn định. **Ràng buộc:** Kết thúc nét mới cập nhật mask; không đổi tọa độ pixel hoặc kết quả thuật toán. **Kiểm tra:** Theo dõi cập nhật vùng DP trong lúc kéo, việc tạo phiên khi kết thúc nét và chiều cao khung khi chạy. Không suy từ phép đo DOM thành kết luận FPS hoặc cảm ứng thật.

### Dòng mã và quyết định P12 đến P13

**Vai trò:** Kỹ sư triển khai checkpoint thuật toán. **Nhiệm vụ:** Gắn bước quan sát với thao tác thực của lõi: đọc tiền nhiệm, so sánh, cập nhật biến, ghi D, ghi parent, chọn điểm cuối và truy vết. **Ràng buộc:** Không hiện kết quả trước dòng ghi; các chế độ tiếp tục cùng trạng thái. **Kiểm tra:** Với IMG-05 tại (2,2), ghi D xong mới hiện 697.3, parent vẫn chưa ghi; bước sau mới lưu (3,1). Nút quan sát phải dừng trước pixel đích.

### Hoàn thiện báo cáo và thuyết minh P25

**Vai trò:** Biên tập viên kỹ thuật cho đồ án CS112. **Nhiệm vụ:** Đối chiếu REQUIRES.md, lấy quá trình xây dựng demo làm trọng tâm báo cáo và viết lời thuyết minh tiếng Việt để chuyển thành WAV. **Ràng buộc:** Chỉ mô tả tính năng, số liệu và kết quả có bằng chứng; phân biệt preview của sinh viên với QA của trợ lý; công bố prompt đã chuẩn hóa. **Kiểm tra:** Ví dụ thuật toán khớp demo; Word/PDF đồng bộ; lời nói rõ, tự nhiên, đủ nội dung trong khoảng 10–12 phút. WAV, video mới và đóng gói thực hiện ở bước sau.

### Yêu cầu nguyên văn trong lượt hoàn thiện

Yêu cầu của người thực hiện: “Thứ tôi cần là demo có voice đầy đủ”.

Yêu cầu của người thực hiện: “Chỉ dùng công cụ tạo giọng chạy cục bộ”.

Yêu cầu của người thực hiện: “Thêm 1 yêu cầu là file nộp chỉ tối đa 400mb, nhưng vẫn đầy đủ source code, report, video demo”.

Các yêu cầu dẫn đến một giọng Việt cục bộ, bổ sung thao tác còn thiếu và kiểm tra giới hạn ZIP. Chưa có thử nghiệm người xem để xác nhận mức độ dễ hiểu của video.

## Tài liệu tham khảo

[1] Shai Avidan và Ariel Shamir. Seam Carving for Content-Aware Image Resizing. ACM Transactions on Graphics, 26(3), 2007. Hồ sơ tác giả MERL TR2007-087: https://shadow.merl.com/publications/TR2007-087. Truy cập 06/10/2026.

[2] Princeton University. Seam Carving Assignment, COS 226, Spring 2026. Đặc tả dual gradient, quấn vòng ở biên E và seam không quấn vòng. https://www.cs.princeton.edu/courses/archive/spring26/cos226/assignments/seam/specification.php. Truy cập 06/10/2026.

[3] Mã nguồn dự án Seam Carving Visualizer tại mốc 06/10/2026: src/core.ts, learningSession.ts, lessonWorker.ts, ImageLearningLab.tsx, DecisionStep.tsx, sourceTrace.ts, App.tsx, geometry.ts; docs/reference/algorithm.md. Thuật toán và chứng minh trong báo cáo được đối chiếu với implementation này.

[4] Hồ sơ phát triển của dự án: docs/development/development_ai_report.md, docs/development/ai_prompt_log.md và các yêu cầu của người thực hiện trong hội thoại. Dùng làm căn cứ tường thuật, không thay cho lịch sử commit.

[5] Bộ QA của dự án tại mốc gốc 06/10/2026 và kiểm tra lại 16/10/2026: qa/reference.py, generate.py, run.mjs, browser.py, report.py; testcases/manifest.json; docs/testing/test_plan.md, testcase_catalog.md, evaluation.md; qa/results/correctness.json, benchmark.json, ui.json, gates.json, unit.json.

[6] Đề bài tập lớn môn Phân tích và Thiết kế thuật toán trong docs/reference/REQUIRES.md do người thực hiện cung cấp. Yêu cầu Input, theo dõi từng bước, Output; source, video, testcase; report nguồn/PDF; tường thuật AI, thực nghiệm và đánh giá.

Công bố AI: nội dung, cấu trúc Word và hoạt động đối chiếu/kiểm tra trong lượt hoàn thiện báo cáo được Codex hỗ trợ trực tiếp. PDF được xuất từ bản nguồn Word và kiểm tra trang sau xuất. Các số liệu benchmark được đọc từ lượt QA đã lưu, không được tạo bằng suy đoán.
