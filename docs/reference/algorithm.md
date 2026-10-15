# Thuật toán và lập luận

## Mô hình

Ảnh làm việc có kích thước `W × H`, tọa độ `(x,y)` từ góc trên trái. Seam dọc gồm đúng một pixel ở mỗi hàng, cột hai hàng liên tiếp lệch nhiều nhất 1. Seam ngang tương tự theo từng cột. Mask `M[y,x]=1` đánh dấu pixel cấm đi qua.

Ứng dụng dùng năng lượng **dual gradient RGB** theo [đặc tả COS 226 của Princeton](https://www.cs.princeton.edu/courses/archive/spring26/cos226/assignments/seam/specification.php):

```text
E(x,y) = sqrt(Σc∈{R,G,B} (Ic(x+1,y)-Ic(x-1,y))²
             + Σc∈{R,G,B} (Ic(x,y+1)-Ic(x,y-1))²)
```

Ở biên, chỉ số hàng/cột **quấn vòng** khi tính năng lượng: trái của cột 0 là `W−1`, trên hàng 0 là `H−1`. Khi tìm seam, đường đi **không quấn vòng**; chỉ xét cột tiền nhiệm `x−1, x, x+1` nếu nằm trong ảnh. Với ảnh có một hàng hoặc cột, gradient theo chiều đó bằng 0. Kênh alpha không tham gia công thức.

## Quy hoạch động

`D[y,x]` là tổng năng lượng nhỏ nhất của seam kết thúc tại `(x,y)`. Nếu ô bảo vệ thì `D[y,x]=∞`. Với ô khác:

```text
D[0,x] = E[0,x]
D[y,x] = E[y,x] + min {D[y−1,p] | p ∈ {x−1,x,x+1} ∩ [0,W−1]}
```

Nếu toàn bộ tiền nhiệm không khả thi, ô hiện tại vẫn là `∞`. Mỗi ô lưu `parent[y,x]` là cột đã chọn. Sau hàng cuối, chọn ô có `D` hữu hạn nhỏ nhất và đi ngược qua `parent`. Nếu không có ô hữu hạn, trả về `null`, UI báo mask đang chặn mọi đường.

**Phá hòa:** duyệt cột từ trái sang phải và chỉ thay kết quả khi chi phí **nhỏ hơn** (`<`), nên khi hòa chọn cột trái nhất ở cả tiền nhiệm và điểm cuối. Không dùng `∞` làm tổng hiện trên UI; bảng nhỏ hiện “—” hoặc “Không khả thi”.

Mã giả theo `DpStepper`:

```text
for y = 0..H−1:
  for x = 0..W−1:
    if M[y,x]: continue
    if y == 0: D[y,x] = E[y,x]; continue
    p = cột có D[y−1,p] nhỏ nhất trong {x−1,x,x+1} hợp lệ
    if D[y−1,p] hữu hạn:
      D[y,x] = E[y,x] + D[y−1,p]
      parent[y,x] = p
x = cột có D[H−1,x] hữu hạn nhỏ nhất
if không có x: return null
for y = H−1..0:
  seam[y] = x
  x = parent[y,x]
return seam
```

Giao diện tạo một `LearningSession` trên **toàn ảnh hiện tại**. Khi Worker khởi tạo, `prepareEnergy()` tính E bằng `energyDetailAt` và trả đầu vào đã chuẩn bị; không gọi một ô DP nào. Ở chế độ từng dòng, mỗi lệnh **Bước tiếp** gọi `DpStepper.stepInstruction()` để tiếp tục generator tới điểm dừng sau thao tác thực tế: đọc D tiền nhiệm, so sánh, cập nhật best/chosen, ghi D, ghi parent, chọn điểm cuối hoặc truy vết. Ở chế độ pixel/nhịp, `step()` tiêu thụ cùng generator đến hết một sự kiện; một nhịp có thể gộp nhiều sự kiện thật. Chuyển chế độ tiếp tục cùng trạng thái, không tính lại pixel đang dở.

Snapshot quyết định đọc trực tiếp `dist`, `parent`, các biến và nhánh so sánh của lõi. Cờ ghi phân biệt D/parent chưa ghi với giá trị thực đã lưu; kết quả không xuất hiện trước thao tác tương ứng. Các tiền nhiệm chưa đọc trong vòng lặp hiện tại vẫn có D đã được tính từ hàng/cột trước. Giao diện đọc ngược parent để vẽ các đường tối ưu tới tiền nhiệm. Đường vàng là phương án từ chosen tạm thời cho tới khi parent được ghi; sau đó là đường đã lưu tới pixel hiện tại. UI không chạy một thuật toán tìm đường khác để tạo hình minh họa.

Khung mã nguồn trích trực tiếp từ `core.ts`, dùng checkpoint vừa thực thi để đánh dấu dòng tương ứng; ẩn các dòng gửi checkpoint khỏi khung đọc mã và giữ số dòng gốc. Đây là instrumentation của các thao tác DP, không phải debugger JavaScript. Khi tìm seam ngang, Worker chuyển vị nội bộ nhưng sự kiện, tiền nhiệm, parent và đường đi hiển thị dùng tọa độ ảnh gốc `(x,y)`; phần biến thô ghi rõ tọa độ lõi chuyển vị. Nút quan sát tính các pixel trước điểm được chọn rồi dừng ngay trước điểm đó, chuyển về chế độ từng dòng; mặc định chọn giữa ảnh. Khi điền xong D, DP chọn điểm cuối nhỏ nhất và truy vết qua parent để trả về seam.

Trình diễn thủ công dừng ở kết quả DP. Phần thao tác ảnh có thể xóa chính seam vừa truy vết bằng `removeSeam()`. Thu nhỏ đến đích lặp chu trình: chuẩn bị E của ảnh hiện tại → điền D và parent → chọn điểm cuối → truy vết → giữ seam để quan sát → xóa seam → chạy lại trên ảnh mới. Giao diện và thao tác xóa dùng chung kết quả của Worker, không chạy một thuật toán DP khác ở phía sau. Tạm dừng giữ bước hiện tại; hủy giữ ảnh hiện tại; reset khôi phục ảnh gốc và xóa lịch sử.

## Tính đúng đắn

Hàng đầu: seam kết thúc tại `(x,0)` chỉ có pixel đó, nên `D[0,x]=E[0,x]` với ô không bảo vệ. Giả sử mọi `D[y−1,p]` là chi phí tối thiểu đến hàng `y−1`. Mọi seam hợp lệ đến `(x,y)` phải đi qua đúng một tiền nhiệm trong ba cột hợp lệ. Bỏ pixel cuối khỏi seam tối ưu sẽ cho một seam tối ưu đến tiền nhiệm ấy; nếu không, thay bằng seam rẻ hơn tạo đường đến `(x,y)` rẻ hơn, mâu thuẫn. Chọn tiền nhiệm có `D` nhỏ nhất và cộng `E[y,x]` là đúng. Quy nạp theo hàng chứng minh mọi `D` đúng. Chọn min ở hàng cuối cho seam dọc tối ưu trên **ảnh hiện tại**; mảng `parent` truy ra đường hợp lệ tương ứng. Ô bảo vệ không được khởi tạo chi phí hữu hạn nên không thể nằm trên seam kết quả.

Seam ngang được tìm và xóa bằng chuyển vị ảnh, mask và (khi cần) năng lượng; do đó bài toán trở thành seam dọc và dùng cùng chứng minh. Hàm xóa kiểm tra chiều dài, miền chỉ số, bước lệch và pixel bảo vệ trước khi chép từng hàng sang ảnh rộng ít hơn một pixel. Không xóa nếu chiều cần giảm đã bằng 1.

## Độ phức tạp

Với ảnh `W × H`:

| Việc | Thời gian | Bộ nhớ phụ |
|---|---:|---:|
| Tính năng lượng toàn ảnh | `Θ(WH)` | `Θ(WH)` cho mảng năng lượng |
| DP và lưu tiền nhiệm | `Θ(WH)` | `Θ(WH)` cho `D` và `parent` |
| Truy vết | `Θ(H)` seam dọc, `Θ(W)` seam ngang | `Θ(H)` hoặc `Θ(W)` cho đường |
| Xóa một seam và mask | `Θ(WH)` | `Θ(WH)` cho ảnh và mask mới |

Chuyển vị ngang dùng thêm `Θ(WH)` thời gian và bộ nhớ. Một lần xóa gồm năng lượng mới, DP và chép ảnh nên vẫn `Θ(WH)`. Nếu xóa `k` seam dọc từ chiều rộng `W`, tổng là `Θ(H Σᵢ₌₀ᵏ⁻¹(W−i)) = Θ(H(kW−k(k−1)/2))`; với seam ngang, đổi vai trò `W,H`. Phiên tính chuẩn bị E trước rồi trực quan từng thao tác hoặc gộp các pixel DP, chọn điểm cuối và truy vết. Worker giữ `E`, `D`, `parent` của toàn ảnh (`Θ(WH)`); giao diện giữ các giá trị đã xử lý và hiển thị cửa sổ tối đa 30 pixel cùng vùng quét trên ảnh chính. Chạy nhanh lặp nhiều bước thực trong một lượt Worker, không tính trước rồi tiết lộ. Các tác vụ xem/xóa seam và thu nhỏ tự chọn 4096 pixel/nhịp. Ảnh, mask hoặc hướng đổi thì hủy phiên cũ. Lịch sử có `Θ(k)` bản ghi tóm tắt; không lưu toàn bộ mảng E/DP của các lượt cũ.

## Giới hạn

Khi trực quan một ô DP, Worker đọc ngược các parent đã lưu để dựng tối đa ba đường tới tiền nhiệm và một đường tới ô hiện tại. Chỉ thực hiện cho sự kiện cuối của mỗi nhịp; không chạy một bài toán tìm seam khác. Đường hiển thị trước khi chọn điểm cuối là đường tối ưu đến pixel đang xét, chưa phải seam tối ưu toàn ảnh. Phần dựng đường thêm `O(H)` cho seam dọc hoặc `O(W)` cho seam ngang mỗi nhịp; chế độ một pixel mỗi nhịp vì thế có thêm chi phí trực quan, còn lõi điền bảng DP vẫn `Θ(WH)`.

DP đảm bảo **seam có năng lượng nhỏ nhất trên ảnh hiện tại**. Sau khi xóa, năng lượng đổi và thuật toán tìm tiếp; quy tắc này **không đảm bảo toàn bộ chuỗi xóa tối ưu toàn cục**. Gradient thấp cũng không đồng nghĩa vùng không quan trọng về mặt ngữ nghĩa. Đường thẳng, hoa văn lặp, khuôn mặt hoặc nhiều vật thể sát nhau dễ bị cong/biến dạng. Mask cứng có thể chặn hoàn toàn seam. Xem thêm bài báo gốc [Avidan & Shamir, *Seam Carving for Content-Aware Image Resizing*, SIGGRAPH 2007](https://dl.acm.org/doi/10.1145/1275808.1276390).
