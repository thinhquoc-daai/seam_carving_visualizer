# Trực quan hóa quy hoạch động trong Seam Carving

Học phần CS112

Mốc mã nguồn và thực nghiệm ngày 06 tháng 10 năm 2026

Thông tin người thực hiện, lớp và giảng viên chưa được cung cấp tại mốc lập báo cáo.

Bản nguồn Word và bản PDF được tạo từ cùng một nội dung. Số liệu thuật toán, testcase và benchmark có bằng chứng máy đọc đi kèm trong dự án.

## Tóm tắt

Đồ án xây dựng demo Seam Carving chạy trong trình duyệt, cho phép đưa ảnh vào, chọn hướng dọc hoặc ngang, đặt vùng bảo vệ và quan sát quy hoạch động trên dữ liệu của ảnh hiện tại. Trọng tâm là quá trình giải: tại mỗi pixel, người dùng thấy các chi phí tiền nhiệm, phép so sánh, giá trị best và chosen, thời điểm ghi D và parent, dòng mã vừa thực thi, lựa chọn điểm cuối và truy vết seam.

Thuật toán DP tìm đường seam có tổng năng lượng nhỏ nhất trên ảnh hiện tại. Năng lượng RGB là đầu vào được chuẩn bị trước; việc xóa pixel được thực hiện bởi hàm removeSeam. Khi giảm nhiều pixel, ứng dụng tính lại năng lượng và chạy lại DP sau mỗi lần xóa. Mask cứng loại các pixel bảo vệ khỏi đường đi.

Ví dụ xuyên suốt dùng IMG-05.png kích thước 4 × 5 từ bộ testcase. Toàn bộ 20 giá trị E, D và parent khớp oracle Python vét cạn; thao tác ghi D tại (2,2), cost cuối và dữ liệu sau xóa cũng được đối chiếu trên demo trình duyệt. Bộ QA hiện có 37 ca Vitest, 97 mục kiểm tra dữ liệu và 33 ca UI đều qua trong phạm vi đã chạy. Báo cáo phân biệt kết quả tự động với các mục cảm ứng thật, trình duyệt khác và đánh giá người dùng chưa thực hiện.

Báo cáo trình bày mô hình, cấu trúc dữ liệu, thiết kế và chứng minh thuật toán, ví dụ theo từng bước, quá trình phát triển cùng AI, thiết kế thực nghiệm và đánh giá. Chương sử dụng AI ghi cả lỗi phát hiện, cách sửa và công cụ kiểm chứng; các thao tác chạy kiểm tra của trợ lý không được quy thành hoạt động độc lập của sinh viên.

## Mục lục

Mục lục tự động trong bản Word và PDF.

## 1 Giới thiệu bài toán

### 1.1 Định hướng và lý do lựa chọn

Theo hồ sơ yêu cầu, đồ án được triển khai với hỗ trợ của AI từ giai đoạn khởi tạo. Người thực hiện liên tục điều chỉnh mục tiêu sang việc nhìn thấy DP thực sự xử lý từng pixel của ảnh upload. Đây là lý do lựa chọn có thể kiểm chứng từ trao đổi: bài toán ảnh tạo một đầu vào dễ quan sát; đường seam, bảng chi phí và vùng bảo vệ cho phép nối trực tiếp quyết định thuật toán với vị trí trên ảnh. Hồ sơ chưa xác nhận một lý do cá nhân khác hoặc việc đề tài do giảng viên hay AI đề xuất, nên báo cáo không gán các nguồn động cơ đó.

Seam Carving tạo điều kiện phân tích tính chất con tối ưu và các bài toán con chồng lặp. Mỗi pixel của hàng mới phụ thuộc tối đa ba pixel ở hàng trước; mỗi chi phí được tính một lần rồi tái sử dụng. Qua demo, người xem có thể kiểm tra một quyết định cụ thể thay vì chỉ nhìn ảnh kết quả.

### 1.2 Nguồn gốc và ứng dụng

Seam Carving được Avidan và Shamir công bố năm 2007 như một phương pháp thay đổi kích thước ảnh theo nội dung [1]. Đường seam nối liên tiếp qua ảnh; loại bỏ seam làm giảm một đơn vị chiều rộng hoặc chiều cao. Bài toán có ứng dụng trong điều chỉnh ảnh cho khung hiển thị và biên tập ảnh. Mức giữ nội dung phụ thuộc hàm năng lượng và cách lựa chọn seam.

Đồ án dùng dual gradient RGB với quy tắc quấn vòng ở biên khi tính E, theo đặc tả bài tập Seam Carving của Princeton [2]. Mã lõi tự cài trong TypeScript [3]. Phiên bản này triển khai tìm và xóa seam với mask cứng; không triển khai chèn seam, forward energy hay mô hình nhận biết vật thể.

### 1.3 Mục tiêu và tiêu chí hoàn thành

- Input: mở PNG/JPEG hoặc ảnh mẫu, chọn hướng xử lý, cỡ cọ và mask bảo vệ.

- Quá trình: quan sát thao tác DP trên ảnh làm việc thật, dừng hoặc tiếp tục theo từng dòng, pixel hoặc nhịp.

- Output: xem seam và tổng năng lượng; khi yêu cầu xóa, nhận ảnh nhỏ hơn đúng một pixel mỗi lượt cùng lịch sử.

- Kiểm chứng: đối chiếu toàn bộ E, D, parent, seam và dữ liệu sau xóa; lưu testcase, oracle, log và mẫu thời gian.

Tiêu chí chính là sự thống nhất giữa dữ liệu đang xử lý và dữ liệu được trực quan. Chất lượng ảnh thu nhỏ là kết quả phụ để xác nhận đường seam đã được áp dụng đúng; đồ án chưa đánh giá định lượng chất lượng thị giác hoặc ngữ nghĩa vật thể.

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

Công thức trên áp dụng khi xóa k seam dọc, 0 < k < W; với ngang đổi vai trò W và H. Một lượt gồm tính E mới, DP và sao chép ảnh. Dựng đường hiển thị từ parent thêm O(H) hoặc O(W) cho sự kiện cuối mỗi nhịp; chi phí trực quan và lịch UI được tách khỏi độ phức tạp lõi. Lịch sử chỉ lưu O(k) bản ghi tóm tắt, không giữ mọi bảng của các lượt cũ.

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

![Hình 1. Ảnh thật được phóng theo từng pixel và các seam tính từ core](assets/example-pixels.png)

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

![Hình 2. Mã nguồn thật dừng tại dòng ghi D của (2,2)](assets/demo-d-write.png)

![Hình 3. D tại (2,2) đã ghi 697.3 trong khi parent còn chưa ghi](assets/demo-d-state.png)

![Hình 4. Bước tiếp theo dừng tại dòng ghi parent trong core.ts](assets/demo-parent-write.png)

![Hình 5. Quyết định đã lưu parent của (2,2) là (3,1)](assets/demo-parent-state.png)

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

![Hình 6. Kết quả seam dọc và cost trên chính demo IMG-05](assets/demo-seam.png)

### 4.6 Xóa seam và chạy lại

removeSeam xóa đúng một pixel ở mỗi hàng, sao chép các pixel còn lại theo thứ tự và cập nhật mask cùng vị trí. Ảnh 4 × 5 trở thành 3 × 5. Không có nội suy ảnh ở bước này. Phiên DP mới có D hoàn tất 0; E được tính lại vì các pixel lân cận đã đổi.

**Bảng 13. Ba lượt xóa dọc với DP được tính lại mỗi lượt**

| Lượt | Kích thước đầu | Seam trên ảnh hiện tại | Cost làm tròn | Kích thước sau |
| --- | --- | --- | --- | --- |
| 1 | 4 × 5 | [3, 3, 2, 2, 1] | 1255.342965896 | 3 × 5 |
| 2 | 3 × 5 | [0, 1, 2, 2, 1] | 1209.765176690 | 2 × 5 |
| 3 | 2 × 5 | [1, 0, 0, 0, 0] | 766.342785956 | 1 × 5 |

Seam lượt hai [0,1,2,2,1] dùng tọa độ của ảnh 3 × 5, không phải ảnh đầu vào 4 × 5. Cost và đường khác lượt một là bằng chứng lần chạy mới. Hash byte RGBA sau lượt một được kiểm tra cả bằng runner lẫn trên canvas demo. Dữ liệu hash đầy đủ lưu trong testcases/expected/IMG-05.json và docs/assets/demo-validation.json.

![Hình 7. Ảnh sau xóa có kích thước 3 × 5 và D khởi tạo lại](assets/demo-after-remove.png)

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

## 6 Tường thuật quá trình phát triển và sử dụng AI

### 6.1 Căn cứ và phân công thực tế

Chương này tổng hợp development_ai_report.md, ai_prompt_log.md, phản hồi trong hội thoại, source hiện tại và bằng chứng QA [4]. Các giai đoạn được sắp theo diễn tiến yêu cầu; dự án hiện không có lịch sử commit đủ để gán mỗi giai đoạn thành một phiên bản hoặc đo số giờ công. Các câu hỏi lặp được gộp, không tạo thêm hoạt động phát triển không có chứng cứ.

Người thực hiện xác định yêu cầu, phản hồi qua quan sát UI, đặt câu hỏi về DP và yêu cầu kiểm chứng. Trợ lý Codex hỗ trợ phân tích, trực tiếp viết/sửa mã, chạy lệnh và tự động hóa trình duyệt. Bộ QA và báo cáo cũng được trợ lý hỗ trợ soạn và chạy. Không có đủ bằng chứng để nói sinh viên tự đọc hoặc sửa mọi dòng mã, hoặc tự chạy độc lập toàn bộ ca kiểm tra.

Phiên lập báo cáo sử dụng Codex dựa trên GPT-6 theo cấu hình phiên. Định danh và biến thể mô hình của các lượt phát triển trước chưa đủ metadata để xác nhận. Skill design-taste-frontend được sử dụng khi có yêu cầu cải thiện UI; ở công đoạn tài liệu dùng hướng dẫn documents và pdf. React 19, TypeScript 5.9, Vite 6 và Vitest 3 thuộc dependency dự án; phiên bản cài cụ thể nằm trong package-lock.json. Python, Chrome CDP, PowerShell và npm phục vụ kiểm tra. Ứng dụng thành phẩm không gọi API AI để tìm seam.

### 6.2 Khởi tạo ứng dụng

Prompt P00 giao nhiệm vụ xây dựng, chạy, kiểm thử và hoàn thiện ứng dụng ngay trong workspace, yêu cầu React/TypeScript/Vite/Canvas, ảnh mẫu, PNG/JPEG, seam hai hướng, hard mask, điều khiển, xuất ảnh, so sánh và tài liệu. AI tạo lõi Seam Carving, Worker, UI và kiểm thử ban đầu. Việc tách core cho phép kiểm tra bằng dữ liệu nhỏ mà không cần mở giao diện.

Một diễn giải ban đầu giữ chế độ lưới riêng để minh họa DP. Người thực hiện nhận ra ma trận này chưa đồng bộ với ảnh upload (P01). Dù có thể dùng cùng lõi, lưới riêng không đáp ứng ưu tiên quan sát DP ngay trên ảnh cụ thể. Đây là sai lệch yêu cầu được sửa qua phản hồi.

### 6.3 Đồng bộ ảnh và thao tác bảo vệ

P02 yêu cầu đồng bộ ảnh, mask, pixel và thêm zoom; P03 tiếp tục phản hồi rằng phần quan sát vẫn chưa khớp hoàn toàn với ảnh. AI chuyển sang ImageLearningLab trên Raster hiện tại, thống nhất E/D/parent/seam với dữ liệu ảnh và sửa ánh xạ tọa độ trong geometry.ts. Ở bản chốt, vùng 6 × 5 chỉ là cửa sổ vào toàn ảnh; zoom không tạo dữ liệu mới.

Việc kiểm chứng được mở rộng từ tính đúng DP sang đúng nguồn RGB và tọa độ. Unit test kiểm tra zoom/cuộn; UI-07 đối chiếu byte RGB ảnh nhỏ và trạng thái E sẵn sàng nhưng D chưa chạy; UI-14 kiểm tra tọa độ ngang; UI-16 kiểm tra cọ 1 pixel khi zoom chỉ bảo vệ pixel mục tiêu. Bài học thu được là dùng chung hàm thuật toán chưa đủ nếu đầu vào và hệ tọa độ còn khác.

### 6.4 Làm rõ DP và chu trình nhiều seam

P04, P05 và P06 yêu cầu làm nổi bật DP trên ảnh thật, đặt câu hỏi DP có tính E từ RGB hay không và phần nào giảm kích thước. AI điều chỉnh giải thích và UI theo trách nhiệm: energyDetailAt tính E, DpStepper tối ưu đường, removeSeam xóa pixel. Các nhãn E, D và parent cùng thanh quy trình được dùng để thấy từng công đoạn.

P07 phản hồi rằng UI quét seam một lượt rồi thu nhỏ liên tục, chưa thể hiện việc DP chạy lại. Chu trình được đổi thành chuẩn bị E → điền D/parent → chọn điểm cuối → truy vết → giữ seam → xóa → tạo phiên trên ảnh mới. UI-22…UI-24 kiểm tra ảnh/mask sau xóa ở hai hướng; các lượt IMG-05 trong chương 4 cung cấp ví dụ cùng số liệu báo cáo. Không được tái sử dụng seam của ảnh cũ cho các lượt mới.

### 6.5 Thiết kế UI và hồi quy chức năng

P08 yêu cầu dùng taste skill để sửa giao diện đơn giản, thích nghi với trải nghiệm; P09 thu hẹp trọng tâm vào DP. AI tổ chức ảnh/công cụ và vùng thuật toán, đặt mã ngay dưới điều khiển, giảm cửa sổ pixel để đọc giá trị. Các phần ảnh phụ chuyển xuống khu vực thao tác riêng.

Sau đó P10 báo các chức năng ban đầu mất hoặc khó truy cập. AI khôi phục xem/xóa seam, giảm đến đích, pause/cancel/reset, xuất PNG, lịch sử và so sánh. Hồi quy này cho thấy cần kiểm tra yêu cầu trước đó khi thay bố cục. UI-21…UI-30 xác nhận các chức năng chính sau hoàn thiện; tập trung DP không được làm đứt workflow đã chấp nhận.

### 6.6 Xử lý UX cọ và bố cục

P11 chỉ rõ cọ làm UI cập nhật liên tục và section truy vết co giãn khi chạy. AI tách nét cọ tạm khỏi state commit, dùng canvas overlay, rồi giữ chiều cao vùng mã và quyết định. Các lượt nhanh gộp bước thật nhằm giảm tần suất gửi dữ liệu.

UI-19 quan sát 40 sự kiện kéo và không có mutation DOM ở vùng DP trong nét cọ; khi kết thúc chỉ tạo một Worker mới. UI-32 lấy mẫu chiều cao mỗi 20 ms trên desktop và mobile; độ dao động ghi nhận 0 pixel. Đây là phép đo DOM và kích thước section, không đo toàn bộ số render React hoặc FPS. Giới hạn được giữ trong đánh giá để tránh suy rộng kết quả.

### 6.7 Từ đoạn mã minh họa tới checkpoint thực thi

P12 yêu cầu dòng nào thuật toán chạy thì UI phải hiện dòng đó liên tục. AI thay cách tô đoạn mã theo giai đoạn bằng generator executeStep và stepInstruction. Các checkpoint phát sau thao tác đọc, so sánh, chọn, ghi D, ghi parent, chọn điểm cuối hoặc truy vết. sourceTrace trích core.ts thật và giữ số dòng; DecisionStep đọc dữ liệu, locals và nhánh so sánh đang có trong core.

Trong hoàn thiện theo P13, các sai lệch cụ thể được sửa: best/chosen xuất hiện trước khai báo; gộp thời điểm ghi D và parent; nhầm ∞ khởi tạo với ô đã tính; seek đi qua pixel đích; truy vết gửi lặp khi đổi chế độ; tác vụ toàn ảnh quá chậm ở từng dòng; bản đồ E chỉ thấy sau kết quả seam. Cờ ghi, điều kiện dừng, tracePublished và tốc độ mặc định được điều chỉnh theo từng lỗi.

Các test execution, decision, learningSession và sourceTrace kiểm tra thứ tự, snapshot, tọa độ và đổi tốc độ. UI-09…UI-14 kiểm tra trạng thái trên browser. Ví dụ IMG-05 trong lượt viết báo cáo kiểm tra lại dòng ghi D tại (2,2) và parent chưa ghi, rồi dòng tiếp mới ghi parent. Kết quả này thay số liệu ví dụ cũ trong bản tường thuật trước, tránh ghép các ảnh 3 × 3 khác nhau thành một ví dụ.

### 6.8 Chuẩn hóa QA và hoàn thiện tài liệu

Sau P14 đối chiếu yêu cầu học phần và P15 soạn tường thuật, yêu cầu mới giao vai trò QA để chuẩn hóa testcase, thực nghiệm và kết quả đánh giá. AI tạo 26 dataset xác định, oracle Python, runner source thực, harness Chrome và log có fingerprint. Kiểm tra so với vét cạn trên lưới nhỏ, đủ E/D/parent và byte sau xóa làm tiêu chí xác nhận.

QA phát hiện DEF-01: thông báo ảnh bị giảm độ phân giải nằm trong details đã đóng. Lúc đầu kiểm tra text đơn thuần chưa phát hiện khả năng nhìn thấy; tiêu chí được sửa thành checkVisibility. App đưa notice ra ngoài details, UI-05 chạy lại qua. ENV-01 xuất hiện khi Vite watch file tải/chép đang bị khóa trên Windows; tải tạm ra ngoài workspace và bỏ qua thư mục QA/results, testcases trong watcher khắc phục gián đoạn. Lượt UI đầu 30/33 được lưu riêng; lượt chốt 33/33 là kết quả dùng đánh giá.

Các lỗi của script QA như selector sai dấu nháy hoặc Infinity thành null khi qua JSON được sửa trước khi chốt. Chúng không được gọi là lỗi thuật toán. Chỉ sửa tiêu chí để phản ánh yêu cầu thực, giữ bằng chứng thất bại và chạy lại các ca liên quan. Báo cáo này đọc số liệu từ JSON của mốc QA, đồng thời tạo và đối chiếu một ví dụ mới từ core và demo.

### 6.9 Prompt tiêu biểu và cách kiểm chứng

**Bảng 14. Prompt kết quả và hoạt động kiểm chứng**

| Prompt | Kết quả nhận được | Kiểm chứng và chỉnh sửa |
| --- | --- | --- |
| P01–P03 | Đồng bộ ảnh/mask; zoom | RGB byte, tọa độ và mask 1 pixel; kiểm tra snapshot. |
| P04–P07 | Tách vai trò E/DP/xóa; nhiều lượt | Bảng D/parent; seam và hash sau xóa lặp. |
| P08–P10 | Bố cục tập trung DP; khôi phục chức năng | Responsive; xem/xóa/đích, xuất PNG và so sánh. |
| P11 | Nét cọ tạm; khung cố định | 40 move, một commit; lấy mẫu chiều cao 20 ms. |
| P12–P13 | Generator và checkpoint thực | D ghi trước parent; đọc/so sánh; đổi chế độ. |
| Yêu cầu QA | Dataset, oracle, runner và báo cáo | 97/97, 33/33; lỗi có bằng chứng trước/sau. |
| Yêu cầu report | Nguồn Word/PDF và ví dụ khớp demo | 20 ô oracle, 428 checkpoint; D/cost/hash browser. |

Nguyên văn prompt P00–P15 có trong docs/ai_prompt_log.md. Phụ lục B của báo cáo trích các prompt quyết định và bổ sung hai yêu cầu QA/report của mốc hiện tại. Tài liệu tường thuật trước là bản lịch sử; các phần từng ghi chưa có benchmark hoặc harness đã được hoàn thành ở mốc QA mới này.

### 6.10 Đánh giá việc dùng AI

AI hỗ trợ triển khai nhiều thành phần nhanh nhưng kết quả đầu chưa tự bảo đảm đúng ưu tiên trực quan. Phản hồi của người thực hiện giúp chuyển yêu cầu mơ hồ thành tiêu chí quan sát được. Kiểm tra độc lập, bất biến và dữ liệu byte giúp phát hiện sai lệch kỹ thuật; browser giúp phát hiện vấn đề không hiện trong build.

Giới hạn của hồ sơ là chưa ghi đủ model từng phiên, thời lượng làm việc hoặc thao tác ngoài hội thoại. Báo cáo công bố phần AI trực tiếp thực hiện, lưu prompt và ghi phương pháp kiểm tra. Việc sinh viên hiểu, xác nhận thông tin cá nhân và trình bày bảo vệ cần được thực hiện trực tiếp; không được dùng báo cáo để khẳng định một quá trình tự làm không có chứng cứ.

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

Kết quả lưu fingerprint source, manifest, harness và input UI. qa/report.py xác nhận fingerprint còn khớp trước khi tổng hợp. Log đầu thất bại do môi trường được lưu cùng bản kiểm tra lại, không bị xóa khỏi lịch sử. Kế hoạch chi tiết và danh mục có trong docs/test_plan.md, docs/testcase_catalog.md, hướng dẫn chạy lại tại qa/README.md [5].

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

**Bảng 16. Môi trường của lượt QA ngày 06 tháng 10 năm 2026**

| Thành phần | Ghi nhận |
| --- | --- |
| Mốc correctness và benchmark | 2026-10-06T12:51:07.202Z |
| Mốc UI | 2026-10-06T12:50:14Z |
| OS | Windows_NT 10.0.26300 / x64 |
| CPU | Intel(R) Core(TM) Ultra 7 255H |
| CPU logic và RAM | 16; 31.37 GiB |
| Node | v24.21.0 |
| Python và Chrome | 3.14.7; Chrome 154.0.8037.59 |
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
| UI Chrome | 33/33 | 0 |
| MAN-01…MAN-04 | NOT_RUN | Chưa kết luận |

Typecheck và production build đều PASS. Kết luận trong phạm vi tự động đã chạy là đạt. 97 mục runner không phải 97 ảnh; 52 ca hướng đã nằm trong 97, không cộng hai nhóm đó lần nữa. Số liệu này không suy ra source coverage 100% hoặc toàn bộ sản phẩm nộp đã đầy đủ.

Đối chiếu kiểm tra mọi E/D/parent của 52 ca; các ca IMG có tới ba lượt xóa ở cả hai hướng, cùng seam/cost và hash RGBA/mask. Unit test bao gồm các lưới nhỏ vét cạn và thời điểm thực thi; UI kiểm tra D ghi trước parent, chuyển chế độ, tọa độ ngang, cọ, input thay đổi và nhiều lượt xóa. Ví dụ IMG-05 đã được kiểm tra lại riêng trong lượt soạn báo cáo, lưu bằng chứng docs/assets/demo-validation.json.

### 8.3 Số đo thời gian lõi

**Bảng 18. Median và p95 từ bảy mẫu sau warm up**

| Dataset | Hướng | Pixel | Điền D ms | Tổng median ms | Tổng p95 ms |
| --- | --- | --- | --- | --- | --- |
| PERF-32 | Dọc | 1,024 | 0.294 | 0.519 | 1.239 |
| PERF-32 | Ngang | 1,024 | 0.266 | 0.383 | 0.701 |
| PERF-64 | Dọc | 4,096 | 0.794 | 0.947 | 2.528 |
| PERF-64 | Ngang | 4,096 | 0.679 | 1.123 | 1.627 |
| PERF-128 | Dọc | 16,384 | 2.692 | 3.394 | 4.234 |
| PERF-128 | Ngang | 16,384 | 2.512 | 4.765 | 6.293 |
| PERF-256 | Dọc | 65,536 | 10.719 | 13.296 | 17.302 |
| PERF-256 | Ngang | 65,536 | 10.933 | 17.221 | 19.164 |
| IMG-15 | Dọc | 256,000 | 51.787 | 61.675 | 75.565 |
| IMG-15 | Ngang | 256,000 | 55.116 | 102.419 | 162.932 |
| IMG-16 | Dọc | 409,600 | 101.768 | 121.853 | 187.170 |
| IMG-16 | Ngang | 409,600 | 100.527 | 155.353 | 187.781 |

![Hình 8. Thời gian điền D trên nhóm PERF cùng pattern và không mask](assets/dp-timing.png)

Từ 32 × 32 đến 256 × 256, thời gian DP tăng cùng quy mô pixel; kết quả phù hợp phân tích mỗi ô xét số tiền nhiệm hữu hạn cố định, nhưng một máy và một nhóm dữ liệu chưa tự chứng minh độ phức tạp. IMG-15 có mask và pattern khác, nên không ghép trực tiếp vào đường tăng của nhóm PERF. Hướng ngang thêm chuyển vị và sao chép; JIT, GC và hệ điều hành khiến mẫu biến thiên.

**Bảng 19. Chi phí phiên trực quan chạy nhanh chưa gồm UI**

| Dataset | Kích thước | Mẫu sau warm up | Median LearningSession ms |
| --- | --- | --- | --- |
| PERF-64 | 64 × 64 | 5 | 3.241 |
| PERF-256 | 256 × 256 | 5 | 50.489 |
| IMG-15 | 640 × 400 | 5 | 184.364 |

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

## 9 Kết luận và đối chiếu yêu cầu

Đồ án đã ứng dụng DP vào tìm seam năng lượng tối thiểu trên ảnh thật, cho phép nhập dữ liệu, quan sát quá trình và xem kết quả. Vai trò DP thể hiện qua các chi phí tiền nhiệm, D/parent, checkpoint source, chọn điểm cuối và truy vết. Thu nhỏ ảnh được nối với chính kết quả ấy và khởi tạo lại mỗi lần ảnh đổi.

Ví dụ IMG-05 thống nhất RGB, E, toàn bộ 20 ô DP, quyết định tại (2,2), seam cuối và ảnh sau xóa. Kết quả kiểm tra tự động đạt trong phạm vi đã chạy; hạn chế chưa đo và hoạt động chưa thực hiện được ghi rõ. Lịch sử sử dụng AI phản ánh chuỗi yêu cầu, lỗi, sửa và kiểm chứng, không chỉ liệt kê tên công cụ.

**Bảng 21. Liên hệ giữa yêu cầu bài toán và sản phẩm**

| Yêu cầu bài tập lớn | Phần báo cáo hoặc bằng chứng |
| --- | --- |
| Giới thiệu và mô hình Input/Output | Chương 1–2. |
| Cấu trúc dữ liệu, thuật toán, đúng đắn, phức tạp | Chương 3; src/core.ts. |
| Ví dụ trạng thái từng bước khớp demo | Chương 4; IMG-05; example.json; demo-validation.json. |
| Thiết kế chức năng và quá trình dùng AI | Chương 5–6; prompt nguyên văn và bảng kiểm chứng. |
| Thiết kế thực nghiệm và bộ testcase | Chương 7; manifest; docs/test_plan.md; testcase_catalog.md. |
| Kết quả và đánh giá | Chương 8; log, JSON, CSV và screenshot QA. |
| Report nguồn và PDF | docs/report.docx và docs/report.pdf từ cùng bản nguồn. |
| Source code và video demo | Source có trong dự án; video chưa được tạo trong phạm vi lượt viết báo cáo. |

Báo cáo nguồn/PDF là một phần của bộ nộp. Video demo vẫn cần thực hiện với kịch bản chương 4 và giới thiệu đầy đủ chức năng. Thông tin trang bìa cần do người thực hiện cung cấp; không có tên, MSSV hoặc giảng viên tự suy đoán trong bản này.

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
| IMG-15 | 640 × 400 | object | center |
| IMG-16 | 640 × 640 | noise | none |
| PERF-32 | 32 × 32 | noise | none |
| PERF-64 | 64 × 64 | noise | none |
| PERF-128 | 128 × 128 | noise | none |
| PERF-256 | 256 × 256 | noise | none |

Danh mục từng ca UI, đầu vào sai, expected và kết quả nằm trong docs/testcase_catalog.md và qa/results/ui.json. Các path dưới đây tương đối từ thư mục dự án, có trong bộ source bàn giao.

**Bảng 23. Bằng chứng dùng trong báo cáo**

| Đường dẫn | Vai trò |
| --- | --- |
| testcases/manifest.json | Seed, kích thước và SHA-256 đầu vào. |
| testcases/expected/IMG-05.json | Cost/seam hai hướng và hash các lượt xóa. |
| docs/assets/example.json | 20 ô, 428 checkpoint core và biến thể mask. |
| docs/assets/demo-validation.json | RGB browser, checkpoint D và hash sau xóa. |
| qa/results/correctness.json | 97 mục kiểm tra dữ liệu. |
| qa/results/benchmark.json và .csv | Mẫu thô và thống kê công đoạn. |
| qa/results/ui.json và screenshots | 33 ca UI và bằng chứng hình. |
| qa/results/gates.json và unit.json | Typecheck, 37 Vitest và build. |
| docs/development_ai_report.md | Tường thuật lịch sử trước chuẩn hóa QA. |
| docs/ai_prompt_log.md | Nguyên văn P00–P15. |
| qa/results/testcase_experiment_bundle.zip | Dữ liệu, script và kết quả QA; cần source app để tái chạy. |

SHA-256 ảnh PNG IMG-05: 5ee9a9d6cfb490e588f3b9f93dd38e38ad13b5c4850c57bf3240939f42d5b570

SHA-256 core.ts ở mốc ví dụ: 8741ad1a017b4f8823f62031d453df4a95b00c75f9b9a9d0a29f3c5e161a3e58

## Phụ lục B Prompt tiêu biểu nguyên văn

### Khởi tạo P00

> Hãy trực tiếp xây dựng, chạy, kiểm thử và hoàn thiện ứng dụng dưới đây trong workspace hiện tại. Tôi cần sản phẩm hoạt động và tài liệu đủ để hiểu, trình diễn và bảo vệ thuật toán.

### Đồng bộ P02

> Sau đây là thứ tự sửa lại cấu trúc:
> - Ở phần chế độ học, hãy làm đồng bộ ảnh mask, pixel, để trực quan cách mà thuật toán xử lý phía bên trong như thế nào.
> - Thêm chức năng zoom in, zoom out ảnh, để user có thể vẽ đường bảo vệ một cách dễ dàng mà không bị chiếm quá nhiền phần bảo vệ so với toàn bộ ảnh.

### Trực quan thật P04

> Thứ tôi cần và chú trọng nhất của đồ án này là trực quan hóa thuật toán, chứ không phải ứng dụng thuật toán sẽ ra sản phẩm như thế nào:
> - Ở đây project đang sử dụng thuật toán quy hoạch động, thì phải trực quan cách nó hoạt động trên từng điểm ảnh, pixel như thế nào. thuật toán chạy ra sao. nó phải là thật chứ không phải mô tả sơ bộ.

### Workflow P07

> Đây là điều mà UI đang không hiển thị đúng workflow.

### Thiết kế P08

> Sử dụng taste skill để sửa UI, Mục tiêu là UI đơn giản, bố cục thích nghi với trải nghiệm người dùng nhất có thể.

### Hồi quy P10

> ủa rồi các chức năng ban đầu đâu mất rồi?

### UX P11

> sửa phần UX, hiện tại khi thao tác sử dụng các chức năng cọ vẽ, bảo vệ điểm chính của ảnh thì UI bị re-render liên tục, và khi Thuật toán DP chạy thì section truy vết trong UI bị co giãn liên tục trông rất lag

### Dòng mã P12

> Tôi muốn phần mã thực thi là khi thuật toán chạy dòng nào thì phần UI phải hiện thị dòng đó liên tục, chứ không phải là show đoạn mã nào đơn thuần như vậy

### Chuẩn hóa QA

> Bạn là một senior Software QA/Tester, sau đây hãy Chuẩn hóa bộ testcase, thực nghiệm và kết quả đánh giá cho project.

### Hoàn thiện báo cáo

> Bạn là một Technical Reporter, dựa vào project hãy Hoàn thiện report nguồn và PDF, dùng một ví dụ khớp demo. Output sẽ được lưu trong docs

P00 ở đây là đoạn mở đầu nguyên văn; toàn bộ yêu cầu khởi tạo dài được lưu trong ai_prompt_log.md. Mã P được gán theo phụ lục lịch sử, không phải ID phiên của công cụ. Những prompt tiếng Việt được giữ nguyên lỗi chính tả để phản ánh đầu vào thực.

## Tài liệu tham khảo

[1] Shai Avidan và Ariel Shamir. Seam Carving for Content-Aware Image Resizing. ACM Transactions on Graphics, 26(3), 2007. Hồ sơ tác giả MERL TR2007-087: https://shadow.merl.com/publications/TR2007-087. Truy cập 06/10/2026.

[2] Princeton University. Seam Carving Assignment, COS 226, Spring 2026. Đặc tả dual gradient, quấn vòng ở biên E và seam không quấn vòng. https://www.cs.princeton.edu/courses/archive/spring26/cos226/assignments/seam/specification.php. Truy cập 06/10/2026.

[3] Mã nguồn dự án Seam Carving Visualizer tại mốc 06/10/2026: src/core.ts, learningSession.ts, lessonWorker.ts, ImageLearningLab.tsx, DecisionStep.tsx, sourceTrace.ts, App.tsx, geometry.ts; docs/algorithm.md. Thuật toán và chứng minh trong báo cáo được đối chiếu với implementation này.

[4] Hồ sơ phát triển của dự án: docs/development_ai_report.md, docs/ai_prompt_log.md và các yêu cầu của người thực hiện trong hội thoại. Dùng làm căn cứ tường thuật, không thay cho lịch sử commit.

[5] Bộ QA của dự án tại mốc 06/10/2026: qa/reference.py, generate.py, run.mjs, browser.py, report.py; testcases/manifest.json; docs/test_plan.md, testcase_catalog.md, evaluation.md; qa/results/correctness.json, benchmark.json, ui.json, gates.json, unit.json.

[6] Đề bài tập lớn môn Phân tích và Thiết kế thuật toán do người thực hiện cung cấp trong hội thoại. Yêu cầu Input, theo dõi từng bước, Output; source, video, testcase; report nguồn/PDF; tường thuật AI, thực nghiệm và đánh giá.

Công bố AI: nội dung, cấu trúc Word và hoạt động đối chiếu/kiểm tra trong lượt hoàn thiện báo cáo được Codex hỗ trợ trực tiếp. PDF được xuất từ bản nguồn Word và kiểm tra trang sau xuất. Các số liệu benchmark được đọc từ lượt QA đã lưu, không được tạo bằng suy đoán.
