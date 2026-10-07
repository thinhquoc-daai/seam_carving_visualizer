# Kịch bản thuyết minh: Trực quan hóa quy hoạch động trong Seam Carving

**Thời lượng dự kiến:** 5 phút, gồm thao tác demo.  
**Người trình bày:** 1 người, xưng “em”. **Người nghe:** giảng viên.  
**Phần lời nói:** 664 đơn vị tách bằng khoảng trắng; cần nói khoảng 145–150 từ/phút, thao tác đồng thời và dành khoảng 25–30 giây cho chuyển màn hình/ngắt nhịp. Mốc thời gian là mục tiêu tập dượt, chưa phải thời gian đo từ một lần trình bày thật.  
**Quy ước:** Chỉ đọc phần “Lời thoại”. Nội dung trong ngoặc vuông là chỉ dẫn, không đọc thành tiếng. Chọn “thầy” hoặc “cô” khi nói. Mục 1, 3, 4 và 5 là tài liệu chuẩn bị, không tính vào 5 phút.

## 1. Những gì project thực sự có

Các nhận định về project dưới đây chỉ lấy từ `docs`, ưu tiên bản hoàn thiện trong [report.md](report.md), [algorithm.md](algorithm.md) và [demo.md](demo.md). [ai_prompt_log.md](ai_prompt_log.md) ghi yêu cầu lịch sử, không tự nó chứng minh tính năng hiện có.

| Nội dung | Điều tài liệu xác nhận |
|---|---|
| Nhập ảnh | PNG/JPEG, ảnh mẫu; tối đa 12 MiB; cạnh dài ảnh làm việc tối đa 640 pixel, có thông báo giảm độ phân giải. |
| Năng lượng | Dual gradient RGB; quấn vòng láng giềng khi tính E ở biên; bỏ alpha. |
| DP | D lưu chi phí đường tối ưu, parent lưu tiền nhiệm; seam không quấn vòng; khi hòa chọn cột nhỏ nhất trong các lựa chọn tại mỗi quyết định và tại điểm cuối. |
| Trực quan | Ảnh, Energy, Mask, Seam; RGB, E, D, parent, tiền nhiệm, best/chosen, mã nguồn thật và thao tác vừa thực thi. Cửa sổ tối đa 6 × 5 là vùng xem của toàn ảnh. |
| Điều khiển | Bước tiếp, Chạy lượt này, Làm lại, quan sát pixel; từng dòng hoặc 1/32/512/4096 pixel mỗi nhịp. |
| Bảo vệ | Cọ, tẩy, xóa mask, zoom; cấm seam qua pixel bảo vệ; thông báo khi không có đường hợp lệ. |
| Xử lý ảnh | DP dọc/ngang, xem/xóa một seam, thu nhỏ đến đích, tạm dừng, hủy, reset, lịch sử và xuất PNG; tính lại E/DP sau mỗi lần xóa. |
| So sánh | Ảnh gốc, Seam Carving, co giãn và cắt giữa; nhãn phần này xuất hiện trong [ảnh chụp demo](assets/demo-seam.png). |
| Ví dụ đã có | IMG-05: 4 × 5, không mask, seam dọc [3,3,2,2,1], cost 1255.342965895559; xóa thành 3 × 5. |
| Kiểm chứng trong docs | Mốc 06/10/2026: 37/37 Vitest, 97/97 mục runner, 33/33 UI Chrome qua; typecheck/build qua. Đây là kết quả đã ghi trong tài liệu, không phải lượt chạy mới khi soạn kịch bản. |

**Giới hạn đã biết:** chỉ tối ưu seam hiện tại; gradient không nhận biết ý nghĩa vật thể; mask có thể chặn hết đường; chưa đánh giá đầy đủ chất lượng ảnh thực, cảm ứng thật, Firefox/Safari và mức dễ hiểu với người dùng. Bản hiện tại chưa triển khai forward energy, chèn seam hoặc nhận diện vật thể.

**Các mục cần xác nhận nếu bổ sung vào demo:**

- [CẦN XÁC NHẬN: Chức năng kéo thả ảnh có trong bản trình diễn hiện tại không?] Có trong yêu cầu ban đầu nhưng tài liệu bản hoàn thiện chưa xác nhận rõ. Kịch bản dưới đây dùng mở file.
- [CẦN XÁC NHẬN: Ảnh và kết quả cụ thể để khẳng định ưu điểm thị giác so với scale/crop.] Docs chưa ghi một đánh giá như vậy. Ví dụ IMG-05 dưới đây dùng để giải thích tính toán, không chứng minh ảnh đẹp hơn.

**Chuẩn bị trước khi bắt đầu tính giờ:**

- Khởi động ứng dụng theo hướng dẫn trong report: `npm.cmd run dev` từ thư mục dự án.
- Chuẩn bị file `testcases/images/IMG-05.png`; có thể nạp sẵn để tránh mất thời gian trong hộp chọn file.
- Tập thao tác chọn đúng pixel (2,2), tọa độ bắt đầu từ 0. Cần theo được lần ghi D và lần ghi parent riêng biệt.
- Để sẵn bảng E/D ở mục 3 nếu muốn chỉ số liệu; đó là ghi chú trong file này, không phải một giao diện nhập ma trận của ứng dụng.
- Phần giải thích từ năng lượng đến tính chất DP chiếm 2 phút 25 giây, khoảng 48% lịch trình. Thao tác xóa và lặp được trình diễn tiếp ở phần 7.
- Nếu thao tác chậm hơn khi tập dượt, giữ phần DP và xóa/tính lại; chuyển thao tác tô mask sang phần hỏi đáp. Không cần đọc hết các số trong bảng 20 ô.

## 2. Kịch bản nói và thao tác — 5 phút

### 1. Đặt vấn đề và giới thiệu — 35 giây (0:00–0:35)

[Mở demo và chọn file testcases/images/IMG-05.png. Kiểm tra ảnh 4 × 5, DP dọc, không mask.]

**Lời thoại**

Em chào thầy/cô. Đề tài của em là trực quan hóa quy hoạch động trong Seam Carving.

Nếu ép ảnh hẹp lại bằng co giãn không đều, vật thể có thể méo. Cắt ảnh thì có thể mất nội dung ở ngoài khung. [KIẾN THỨC BỔ SUNG — K1]

Seam Carving thu nhỏ ảnh bằng cách xóa một đường pixel liên thông, gọi là seam. Với hướng dọc, mỗi hàng mất một pixel. Demo này cho thấy quy hoạch động chọn đường ấy như thế nào.

### 2. Bước 1: Chuẩn bị năng lượng — 25 giây (0:35–1:00)

[Bật Energy, chỉ vào bản đồ năng lượng, rồi bật lại ảnh để quan sát pixel. Chỉ bộ đếm E 20/20 và D 0/20.]

**Lời thoại**

Đầu tiên là bản đồ năng lượng, hay energy map. Project đo chênh lệch màu RGB giữa các láng giềng ngang và dọc, bình phương, cộng rồi lấy căn.

Năng lượng cao biểu thị vùng đổi màu mạnh; chưa đồng nghĩa vật thể quan trọng. E đã sẵn sàng, nhưng DP chưa chạy. Từ E, ta xây bảng chi phí.

### 3. Bước 2: Định nghĩa trạng thái và điền bảng — 37 giây (1:00–1:37)

[Giữ Từng dòng lệnh. Bấm Bước tiếp đến lần ghi D đầu tiên; chỉ bảng D. Đặt công thức ở mục 3 của tài liệu này bên cạnh nếu cần.]

**Lời thoại**

D tại hàng y, cột x là tổng năng lượng nhỏ nhất của đường đi từ hàng đầu đến pixel đó.

Hàng đầu, D bằng E. Những hàng sau, ta lấy E hiện tại cộng D nhỏ nhất trong ba ô phía trên: trái, giữa, phải. Ở mép ảnh, chỉ xét ô nằm trong ảnh.

Bảng được điền từ trên xuống, từng hàng từ trái qua phải. Parent lưu tiền nhiệm đã chọn. Như vậy, mỗi ô nhớ cả chi phí tốt nhất và đường để quay lại.

### 4. Bước 3: Tính một quyết định trên ảnh thật — 36 giây (1:37–2:13)

[Bấm Làm lại → Xem pixel → chọn (2,2) → Xem DP chọn đường trên ảnh. Có 10 pixel đã hoàn tất. Bấm Bước tiếp qua đọc, so sánh, chọn; dừng ở dòng ghi D, rồi bấm tiếp để ghi parent.]

**Lời thoại**

Xét pixel cột hai, hàng hai, tính từ số không. Ba chi phí phía trên khoảng năm trăm tám mươi ba, năm trăm bảy mươi bảy phẩy sáu và bốn trăm chín mươi sáu phẩy ba.

Ta chọn số cuối, cộng năng lượng pixel khoảng hai trăm linh một, được D khoảng sáu trăm chín mươi bảy phẩy ba.

[dừng 1 giây] D vừa xuất hiện, parent còn chưa ghi. Bước tiếp mới lưu tiền nhiệm cột ba, hàng một. Đây là quyết định thật của DP.

### 5. Bước 4: Truy vết seam — 24 giây (2:13–2:37)

[Bấm Xem một seam để hoàn tất lượt. Chỉ ô nhỏ nhất ở hàng cuối, các mũi tên parent và seam màu vàng.]

**Lời thoại**

Khi bảng hoàn tất, ta chọn D nhỏ nhất ở hàng cuối, rồi truy vết ngược, hay backtracking, theo parent.

Ví dụ này kết thúc tại cột một, có tổng khoảng một nghìn hai trăm năm mươi lăm phẩy ba. Đường vàng chính là seam tìm được. Ảnh vẫn bốn nhân năm; ta mới tìm đường, chưa xóa.

### 6. Vì sao là quy hoạch động? — 23 giây (2:37–3:00)

[Chỉ các ô cùng dùng lại chi phí của hàng trước. Nhấn mạnh “cả đường đi”.]

**Lời thoại**

Các ô dùng lại bài toán con đã giải. Đường tối ưu cũng phải có phần trước tối ưu. Nhờ hai tính chất này, DP xét mỗi ô tối đa ba tiền nhiệm: thời gian tỷ lệ W nhân H, trong khi vét cạn có thể gặp số đường tăng theo hàm mũ.

### 7. Bước 5: Xóa seam, tính lại và thử bảo vệ — 80 giây (3:00–4:20)

[Bấm Xóa một seam. Chỉ kích thước 3 × 5 và D 0/15. Nhập Rộng đích = 1 → Thu nhỏ đến đích; mở Lịch sử xóa seam sau khi hoàn tất.]

**Lời thoại**

Bây giờ em xóa seam. Mỗi hàng bỏ đúng một pixel, nên chiều rộng từ bốn còn ba. Các pixel còn lại được giữ theo thứ tự.

Tại sao phải tính lại? Vì sau khi xóa, các pixel có láng giềng mới. Năng lượng có thể đổi, nên bảng DP và seam tiếp theo phải được tính trên ảnh mới.

Em đặt chiều rộng đích bằng một. Hai lượt tiếp theo lặp lại đúng chu trình: tính năng lượng, điền bảng, truy vết rồi xóa. Lịch sử giúp đối chiếu các lượt.

[Reset ảnh gốc. Chọn Cọ vẽ, cỡ 1 px; zoom và tô đúng (2,2), rồi bấm Xem một seam.]

Với vùng bảo vệ, pixel đã tô bị cấm đi qua; chi phí D ở đó là vô cực. Đường tìm được phải tránh vùng này. Nếu chặn mọi đường, ứng dụng báo không có seam hợp lệ.

[Chỉ DP ngang và Tải PNG.]

Ứng dụng còn xử lý hướng ngang và xuất ảnh PNG. Sau phần thao tác, em xin chốt kết quả.

### 8. Kết quả, giới hạn và kết thúc — 40 giây (4:20–5:00)

[Giữ màn hình kết quả. Nói chậm câu giới hạn; dừng 2 giây trước lời cảm ơn.]

**Lời thoại**

Demo đã nối được pixel ảnh, năng lượng, bảng D, parent và dòng mã với seam thực sự bị xóa.

Tuy nhiên, DP chỉ bảo đảm seam có năng lượng nhỏ nhất trên ảnh hiện tại. Cả chuỗi xóa chưa được bảo đảm tối ưu toàn cục; đường thẳng hoặc khuôn mặt vẫn có thể biến dạng.

Hướng phát triển được báo cáo đề xuất là đánh giá mức dễ hiểu và thêm khả năng phát lại phiên; hiện chưa triển khai.

Em cảm ơn thầy/cô. Em xin nhận câu hỏi.

## 3. Bảng và công thức để chỉ khi nói hoặc dùng khi bảo vệ

Phần này không đọc toàn bộ trong 5 phút. Ví dụ lấy từ chương 4 của [report.md](report.md), dữ liệu đầy đủ ở [assets/example.json](assets/example.json), bằng chứng demo ở [assets/demo-validation.json](assets/demo-validation.json). Không có ví dụ số tự tạo.

### 3.1. Năng lượng và ký hiệu

- Tọa độ (x,y): x là cột, y là hàng; bắt đầu từ 0.
- `E[y,x]`: năng lượng riêng của pixel.
- `D[y,x]`: tổng năng lượng tối thiểu của đường hợp lệ từ hàng đầu tới pixel.
- `M[y,x]`: mask, 1 là bảo vệ. Không dùng M để gọi bảng DP trong bài nói này.
- `parent[y,x]`: cột tiền nhiệm đã chọn trong bài toán dọc.

```text
E(x,y) = sqrt(
  Σc∈{R,G,B} (Ic(x+1,y) − Ic(x−1,y))²
  + Σc∈{R,G,B} (Ic(x,y+1) − Ic(x,y−1))²
)
```

Biên năng lượng dùng quấn vòng. Với một hàng/cột, gradient theo chiều đó bằng 0. Alpha không tham gia năng lượng. Tại (2,2): Δx² = 8603; Δy² = 31789; E = sqrt(40392) = 200.97761069333072. “Quan trọng” ở đây chỉ là tín hiệu theo gradient hoặc yêu cầu giữ bằng mask, không phải nhận biết vật thể.

**E của ảnh 4 × 5:**

| y / x | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| 0 | 396.883 | 384.046 | 329.604 | 279.152 |
| 1 | 298.562 | 253.393 | 298.496 | 217.150 |
| 2 | 187.691 | 322.483 | 200.978 | 302.876 |
| 3 | 283.090 | 376.186 | 306.687 | 326.388 |
| 4 | 297.782 | 251.376 | 265.814 | 270.294 |

### 3.2. Truy hồi và biên

```text
Nếu M[y,x] = 1: D[y,x] = ∞; không được đi qua.
Nếu không bảo vệ:
  D[0,x] = E[0,x]
  D[y,x] = E[y,x] + min D[y−1,p]
  với p ∈ {x−1,x,x+1} và 0 ≤ p < W.
```

Ở cột 0 chỉ xét cột 0 và 1 của hàng trước nếu chúng tồn tại; ở cột W−1 chỉ xét W−2 và W−1. Với W = 1 chỉ có cột 0. Không có tiền nhiệm hữu hạn thì D vẫn là ∞. Ô chưa xử lý và ô đã xác định không khả thi phải được phân biệt trên UI.

Duyệt y tăng, trong mỗi hàng x tăng. Tiền nhiệm duyệt cột nhỏ trước, chỉ thay best khi nhỏ hơn nghiêm ngặt; vì thế hòa thì giữ cột nhỏ hơn. Quy tắc ở điểm cuối tương tự.

### 3.3. Tính lần lượt đủ 20 ô

Mọi số trong bảng dưới làm tròn ba chữ số để đọc; dấu “≈” được hiểu cho toàn bộ cột kết quả. Kết quả được tính từ số đầy đủ trong JSON, không cộng nối các số đã làm tròn. Sai khác 0.001 khi tự cộng số hiển thị có thể do làm tròn.

| Bước | Pixel (x,y) | Phép tính từ năng lượng và D hàng trước | D ≈ | parent (cột) |
|---|---|---|---:|---:|
| 1 | (0,0) | E = 396.883 | 396.883 | -1 |
| 2 | (1,0) | E = 384.046 | 384.046 | -1 |
| 3 | (2,0) | E = 329.604 | 329.604 | -1 |
| 4 | (3,0) | E = 279.152 | 279.152 | -1 |
| 5 | (0,1) | 298.562 + min(396.883; 384.046) | 682.607 | 1 |
| 6 | (1,1) | 253.393 + min(396.883; 384.046; 329.604) | 582.997 | 2 |
| 7 | (2,1) | 298.496 + min(384.046; 329.604; 279.152) | 577.649 | 3 |
| 8 | (3,1) | 217.150 + min(329.604; 279.152) | 496.302 | 3 |
| 9 | (0,2) | 187.691 + min(682.607; 582.997) | 770.689 | 1 |
| 10 | (1,2) | 322.483 + min(682.607; 582.997; 577.649) | 900.131 | 2 |
| 11 | (2,2) | 200.978 + min(582.997; 577.649; 496.302) | 697.280 | 3 |
| 12 | (3,2) | 302.876 + min(577.649; 496.302) | 799.178 | 3 |
| 13 | (0,3) | 283.090 + min(770.689; 900.131) | 1053.779 | 0 |
| 14 | (1,3) | 376.186 + min(770.689; 900.131; 697.280) | 1073.466 | 2 |
| 15 | (2,3) | 306.687 + min(900.131; 697.280; 799.178) | 1003.967 | 2 |
| 16 | (3,3) | 326.388 + min(697.280; 799.178) | 1023.667 | 2 |
| 17 | (0,4) | 297.782 + min(1053.779; 1073.466) | 1351.560 | 0 |
| 18 | (1,4) | 251.376 + min(1053.779; 1073.466; 1003.967) | 1255.343 | 2 |
| 19 | (2,4) | 265.814 + min(1073.466; 1003.967; 1023.667) | 1269.781 | 2 |
| 20 | (3,4) | 270.294 + min(1003.967; 1023.667) | 1274.261 | 2 |

**Bảng tích lũy sau khi điền xong:**

| y / x | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| 0 | 396.883 | 384.046 | 329.604 | 279.152 |
| 1 | 682.607 | 582.997 | 577.649 | 496.302 |
| 2 | 770.689 | 900.131 | 697.280 | 799.178 |
| 3 | 1053.779 | 1073.466 | 1003.967 | 1023.667 |
| 4 | 1351.560 | 1255.343 | 1269.781 | 1274.261 |

Mốc để giải thích khi chỉ bảng: hàng 0 khởi tạo từ E; hàng 1 chỉ dùng hàng 0; hàng 2 dùng hàng 1; tiếp tục đến hàng 4. Mỗi bước chỉ ghi ô hiện tại; các ô trước giữ nguyên.

Tại (2,2), phép tính với số đầy đủ là:

```text
D[2,2]
= 200.97761069333072
  + min(582.9972836596603, 577.6485193189181, 496.3020061236589)
= 697.2796168169896

parent[2,2] = 3  →  pixel (3,1)
```

UI làm tròn một chữ số nên hiện E = 201.0, D tiền nhiệm = 583.0 / 577.6 / 496.3, D mới = 697.3. D xuất hiện trước parent. Đường vàng trước lúc ghi parent phản ánh chosen tạm thời; sau đó phản ánh lựa chọn đã lưu. Đường tới (2,2) chưa phải seam hoàn chỉnh toàn ảnh.

### 3.4. Truy vết, tính đúng và lần xóa tiếp

Hàng cuối có giá trị nhỏ nhất tại x = 1. Truy vết:

```text
(1,4) → (2,3) → (2,2) → (3,1) → (3,0)
```

Đảo lại thứ tự từ trên xuống, seam là [3,3,2,2,1]. Cost đầy đủ 1255.342965895559; UI hiện 1255.3. Tổng E trên seam bằng cost.

**Vì sao tối ưu:** hàng đầu đúng vì đường chỉ có một pixel. Giả sử hàng trước đã đúng: mọi đường tới ô hiện tại phải qua một tiền nhiệm hợp lệ. Nếu phần đường tới tiền nhiệm chưa tối ưu, thay bằng phần rẻ hơn sẽ giảm tổng chi phí. Vì thế chọn min của hàng trước rồi cộng E là đúng. Quy nạp cho cả bảng; chọn min ở hàng cuối và lần theo parent thu được seam tối ưu trên ảnh hiện tại.

Mỗi lần xóa, một pixel mỗi hàng cùng phần mask tương ứng bị bỏ. Ảnh 4 × 5 thành 3 × 5; phiên mới có E được chuẩn bị và D hoàn tất 0/15. Nếu tiếp tục xuống rộng 1:

| Lượt | Kích thước đầu | Seam | Cost ≈ | Kích thước sau |
|---|---|---|---:|---|
| 1 | 4 × 5 | [3,3,2,2,1] | 1255.342966 | 3 × 5 |
| 2 | 3 × 5 | [0,1,2,2,1] | 1209.765177 | 2 × 5 |
| 3 | 2 × 5 | [1,0,0,0,0] | 766.342786 | 1 × 5 |

Mỗi seam dùng tọa độ của ảnh tại lượt tương ứng. Không được lấy seam cũ để xóa tiếp.

### 3.5. Phạm vi của độ phức tạp

Theo [algorithm.md](algorithm.md): tính E toàn ảnh Θ(WH); điền D/parent Θ(WH) thời gian và bộ nhớ; chọn điểm cuối dọc Θ(W); truy vết dọc Θ(H); xóa và cập nhật mask Θ(WH). Hướng ngang dùng chuyển vị, vẫn Θ(WH) cho một lượt đầy đủ.

Vét cạn liệt kê các đường nên số đường có thể tăng theo hàm mũ theo chiều dài đường; không nói mọi ảnh đều có đúng ba lựa chọn ở mọi bước. DP tính mỗi trạng thái một lần và tái sử dụng nó. Chi phí dựng đường phục vụ trực quan, gửi dữ liệu và vẽ UI được tách khỏi độ phức tạp lõi; không suy từ Θ(WH) ra tốc độ khung hình.

## 4. Câu hỏi giảng viên có thể hỏi

**1. DP có phải là bước tính năng lượng từ RGB không?**

Không. Hàm năng lượng chuẩn bị E từ RGB. DP dùng E và mask để tìm đường có tổng chi phí nhỏ nhất, lưu D/parent và truy vết. Hàm removeSeam sau đó mới xóa pixel. Nguồn: algorithm.md; report.md, mục 3 và 5.

**2. Vì sao không chọn pixel có E nhỏ nhất ở từng hàng?**

Các pixel phải liên thông; hơn nữa, E của một pixel không phản ánh chi phí cả đường đi tới nó. D lưu tổng tối ưu từ hàng đầu, nên quyết định dựa trên E hiện tại cộng D tiền nhiệm. Nguồn: định nghĩa seam, truy hồi và chứng minh trong report.md, mục 2.1 và 3.3–3.5.

**3. Vì sao phải tính lại sau mỗi lần xóa?**

Láng giềng và kích thước ảnh thay đổi, nên E và bài toán DP cũng đổi. Ví dụ lần đầu có seam [3,3,2,2,1], còn lần hai trên ảnh 3 × 5 có seam [0,1,2,2,1]. Tối ưu mỗi lượt không bảo đảm tối ưu toàn bộ chuỗi. Nguồn: report.md, mục 4.6; algorithm.md.

**4. Nếu hai đường bằng chi phí, hoặc mask chặn hết đường thì sao?**

Lõi ưu tiên cột nhỏ nhất tại tiền nhiệm và điểm cuối bằng chi phí, tạo kết quả xác định. Khi hàng cuối không có D hữu hạn, không có seam hợp lệ; trả null và báo bị chặn, không xóa ảnh. Nguồn: algorithm.md.

**5. Làm sao biết dữ liệu trực quan là kết quả chạy thật?**

Snapshot đọc D, parent và các biến từ lõi đang chạy; dòng mã lấy từ source thật. Bằng chứng trong docs kiểm tra D xuất hiện trước parent, RGB đầu vào, cost và byte ảnh sau xóa. Ví dụ IMG-05 có đủ 20 ô đối chiếu oracle vét cạn. Mốc QA ghi 37/37 Vitest, 97/97 mục dữ liệu, 33/33 UI Chrome; không đồng nghĩa đã kiểm chứng mọi đầu vào. Nguồn: assets/demo-validation.json; report.md, chương 4; evaluation.md.

## 5. Danh sách kiến thức bổ sung và nguồn

**[KIẾN THỨC BỔ SUNG — K1]** Phần mở đầu dùng kiến thức chung: co giãn không đều có thể làm thay đổi tỷ lệ hình dạng vật thể; crop loại nội dung ngoài khung cắt. Co giãn đồng đều giữ tỷ lệ hình dạng nên không được nói mọi thao tác scale đều làm méo ảnh. Đây là lời dẫn về phương pháp, không phải kết quả thực nghiệm chất lượng của project.

Nguồn kiểm tra: Avidan và Shamir, [Seam Carving for Content-Aware Image Resizing, phần mở đầu](https://www.merl.com/publications/docs/TR2007-087.pdf). Không đưa các chức năng khác của bài báo vào danh sách chức năng project.

Không sử dụng kiến thức bổ sung nào khác. Hướng phát triển “đánh giá mức dễ hiểu” và “lưu/phát lại phiên” đã được đề xuất trong report.md, mục 8.6; chúng là đề xuất, chưa phải tính năng hiện có.

## 6. Tự kiểm tra trước khi trình bày

- [x] Tính năng, tên nút và ví dụ dựa trên docs; không coi yêu cầu lịch sử là tính năng đã hoàn thiện.
- [x] D là bảng DP, M là mask; biên E quấn vòng nhưng đường seam không quấn vòng.
- [x] Bảng 20 ô, parent và cost được tính kiểm tra lại từ số liệu đầy đủ; seam khớp [3,3,2,2,1].
- [x] Phân biệt E của pixel với D của cả đường; ghi D trước parent; seam vàng.
- [x] Giải thích cơ sở, truy hồi, biên, thứ tự, tái sử dụng bài toán con và cấu trúc con tối ưu.
- [x] Không khẳng định Seam Carving luôn tốt hơn scale/crop hoặc chuỗi xóa tối ưu toàn cục.
- [x] Tách lời nói, thao tác, bảng tra cứu và câu hỏi bảo vệ; đánh dấu kiến thức ngoài docs.
- [ ] Tập dượt trên máy trình diễn để xác nhận đúng 5 phút; thời lượng chưa được đo thực tế.
