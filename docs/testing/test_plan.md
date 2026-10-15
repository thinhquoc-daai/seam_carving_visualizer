# Thiết kế bộ testcase và thực nghiệm

## 1. Mục tiêu

Kiểm tra tính thống nhất giữa ảnh/mask đầu vào, năng lượng E, bảng D, parent, thao tác mã nguồn, seam và dữ liệu sau xóa. Ưu tiên kiểm chứng quyết định DP và quá trình người dùng quan sát được. Kết quả ảnh thu nhỏ là một đầu ra cần kiểm tra kích thước/pixel; chất lượng thẩm mỹ được đánh giá riêng.

Bộ bàn giao gồm dữ liệu vật lý trong `testcases`, script tạo dữ liệu/oracle trong `qa`, kết quả có ID và fingerprint trong `qa/results`, cùng danh mục và đánh giá ở `docs`. Hướng dẫn tái chạy: [qa/README.md](../../qa/README.md).

## 2. Cấp kiểm thử và đơn vị đếm

| Cấp | Đơn vị | Phạm vi |
|---|---|---|
| Regression Vitest | 37 ca runner | Lõi, phiên, checkpoint, snapshot, mã nguồn và tọa độ |
| Dataset | 26 đầu vào | 6 ma trận E quy định, 16 ảnh RGB, 4 ảnh đo hiệu năng |
| Đối chiếu theo hướng | 52 ca | Mỗi dataset kiểm tra dọc và ngang |
| Đầu vào lõi sai | 9 ca | Kích thước/độ dài sai, seam sai hoặc cắt mask |
| Kiểm tra biến đổi | 5 ca | Cộng hằng số, nhân dương, chuyển vị, alpha và bổ sung mask |
| Integrity | 31 mục | Hash 26 bộ dữ liệu và 5 file phục vụ UI |
| UI tự động | 33 ca | Input, từng dòng, tọa độ, cọ, seam, workflow, xuất và bố cục |

97 mục trong `correctness.json` là tổng 52 + 9 + 5 + 31. Các cấp có thể kiểm tra cùng một yêu cầu; không cộng chúng thành số lượng ảnh hoặc tỷ lệ coverage mã nguồn.

## 3. Thiết kế dữ liệu

### 3.1. Nhóm và độ phức tạp

- **DP-01…DP-06:** ma trận 3 × 3 đến 5 × 5; đồng năng lượng, đường chéo duy nhất, năng lượng 0, hành lang mask, hàng chặn và mask kín. Có một số kết quả tính tay để kiểm tra cả bộ sinh oracle.
- **IMG-01…IMG-10:** ảnh 1 × 1, một hàng/cột, hình chữ nhật nhỏ, gradient, nhiễu, alpha, mask trung tâm và hàng/cột chặn. Kích thước nhỏ cho phép vét cạn đường đi.
- **IMG-11…IMG-13:** 16 × 12, 64 × 48, 128 × 96; ô bàn cờ, sọc và vật thể giữa ảnh có mask. Kiểm tra nhiều cạnh/hoa văn và xóa lặp.
- **IMG-14…IMG-16:** 256 × 192, 640 × 400, 640 × 640; nhiễu và vật thể với mask. Ca lớn nhất có 409.600 pixel, nằm trong giới hạn ảnh làm việc của UI.
- **PERF-32…PERF-256:** nhiễu có seed 112, hình vuông tăng kích thước. Cùng cách sinh và cùng chính sách mask giúp so sánh theo quy mô; giá trị pixel ở các kích thước khác nhau không được coi là cùng một ảnh phóng to.
- **File UI riêng:** JPEG 5 × 4; PNG 800 × 600 để kiểm tra giảm về 640 × 480; TXT không hỗ trợ; PNG hỏng; PNG vượt 12 MiB.

Dữ liệu đều do script tạo, không dùng ảnh có bản quyền từ bên ngoài. Nhiễu dùng LCG 32 bit được ghi rõ trong manifest. Seed, công thức pattern, kích thước, mask và SHA-256 giúp tái lập. PNG mask dùng trắng = bảo vệ và đen = không bảo vệ; byte mask dành cho chương trình dùng 1/0.

### 3.2. Phân biệt dữ liệu lõi và dữ liệu UI

Ca DP đưa mảng E không âm được quy định trực tiếp vào `DpStepper`, dùng để kiểm tra truy hồi và phá hòa. PNG đi kèm ca này không có E tương ứng với mảng quy định; không dùng cost của ca DP làm kết quả mong đợi khi upload PNG đó.

Ca IMG tính E từ RGB thật bằng quy tắc gradient quấn vòng, bỏ alpha. UI dùng dữ liệu sau khi trình duyệt decode và, nếu cần, giảm kích thước. JPEG được kiểm chứng bằng vét cạn trên RGB ảnh làm việc thu từ thông điệp khởi tạo Worker; không giả định JPEG giữ nguyên byte RGB nguồn. Ảnh PNG opaque nhỏ được đối chiếu byte với fixture.

Mask fixture được runner nạp vào lõi. UI hiện chưa nhập file mask; các ca UI dùng cọ hoặc thao tác ô để tạo mask. Khi trình diễn thủ công, dùng ảnh mask để đối chiếu vị trí cần tô.

## 4. Oracle và tiêu chí đúng

### 4.1. Kết quả mong đợi

`qa/reference.py` không import source TypeScript. Nó tính E, giải đường đi và xóa pixel trong tọa độ vật lý bằng Python.

- Với cả hai chiều không vượt 6 pixel: liệt kê mọi đường hợp lệ, ghi chi phí tối thiểu và parent tại từng trạng thái. Đây là cách giải độc lập với recurrence DP của sản phẩm.
- Với dữ liệu lớn: một implementation Python riêng của cùng recurrence. Đây là đối chiếu implementation, không phải chứng minh bằng thuật toán khác.
- Phá hòa so sánh đường từ điểm cuối ngược về đầu để phản ánh chọn cột nhỏ nhất tại điểm cuối và từng parent. Không dùng thứ tự từ đầu đường để thay quy tắc của sản phẩm.
- Sau tối đa ba lượt xóa trên các ca IMG, lưu cost/seam, kích thước và SHA-256 của RGBA/mask ảnh mới. Hàm xóa Python lọc tọa độ vật lý, không tái sử dụng chuyển vị/xóa của sản phẩm.

Oracle nén lưu E trong tọa độ ảnh gốc, D và parent trong tọa độ lõi của hướng tương ứng. Runner kiểm tra **toàn bộ các ô**, kể cả Infinity ở ô bị chặn. Seam/parent phải khớp chính xác; số thực được so với dung sai `1e-8 + |expected| × 1e-12`. Không làm tròn trước khi kiểm tra.

### 4.2. Bất biến và kiểm tra biến đổi

Mỗi seam hữu hạn phải có đúng chiều dài, tọa độ nguyên trong miền, hai vị trí liên tiếp lệch tối đa 1, không đi qua mask và có tổng E bằng cost. Xóa seam phải giữ nguyên mọi byte pixel/mask còn lại theo oracle.

Năm kiểm tra biến đổi hỗ trợ phát hiện sai lệch: cộng cùng hằng số vào E không đổi seam và tăng cost theo chiều dài; nhân E với số dương giữ seam; seam ngang tương đương seam dọc của ảnh chuyển vị; đổi alpha không đổi E; bổ sung mask không làm chi phí tối thiểu giảm.

Các kiểm tra này bổ sung cho đối chiếu oracle, không được coi là bao phủ mọi đầu vào có thể xảy ra.

## 5. Ma trận truy vết yêu cầu

| Yêu cầu | Dữ liệu/kiểm thử | Ca UI |
|---|---|---|
| R01 — PNG/JPEG, file sai và giới hạn dung lượng | File UI riêng | UI-01…UI-06 |
| R02 — Cùng ảnh làm việc và thông báo giảm kích thước | UI-RESCALE, IMG-04 | UI-05, UI-07 |
| R03 — E từ RGB, biên và alpha | IMG-01…IMG-06; META-04; `core.test.ts` | UI-06…UI-08 |
| R04 — Chi phí DP tối thiểu và parent | 52 ca hướng; oracle vét cạn/recurrence | UI-09, UI-11, UI-21 |
| R05 — Phá hòa xác định | DP-01, DP-03; `core.test.ts` | Đối chiếu cost/seam trong các ca preview |
| R06 — Bảo vệ cứng và không có seam | DP-04…DP-06, IMG-07…IMG-10, INV-08 | UI-16…UI-20 |
| R07 — Seam hợp lệ và giới hạn xóa | Bất biến 52 ca; INV-04…INV-09 | UI-22…UI-25 |
| R08 — Hướng ngang và tọa độ vật lý | Mọi dataset ngang; META-03; `decision.test.ts` | UI-14, UI-24 |
| R09 — D/parent ghi đúng thời điểm, mã đúng checkpoint | `execution.test.ts`, `decision.test.ts`, `sourceTrace.test.ts` | UI-09, UI-11, UI-12 |
| R10 — Quan sát đúng pixel đích | PNG IMG-04 | UI-10 |
| R11 — Chuyển chế độ và truy vết không lặp | `execution.test.ts`, `decision.test.ts` | UI-13 |
| R12 — Tính lại E/DP sau xóa, pixel/mask không lệch | Oracle xóa lặp; `learningSession.test.ts` | UI-22…UI-24 |
| R13 — Tạm dừng, tiếp tục, hủy và reset | IMG-16; trạng thái Worker | UI-26…UI-28 |
| R14 — Cọ/tẩy/zoom, cập nhật UI trong nét | `geometry.test.ts`; mask gửi Worker | UI-16…UI-19 |
| R15 — Kết quả xuất và so sánh | File PNG tải và canvas so sánh | UI-29, UI-30 |
| R16 — Responsive, kích thước ổn định | Viewport 1440, 1024, 390 | UI-31, UI-32 |
| R17 — Kết quả bất đồng bộ lỗi thời | Đổi ảnh/hủy/reset khi có phiên | UI-15, UI-27, UI-28 |
| R18 — Lỗi runtime | Runtime.exceptionThrown | UI-33 |

Không đo coverage dòng/nhánh source; ma trận trên là truy vết yêu cầu đến bằng chứng cụ thể.

## 6. Thiết kế thực nghiệm thời gian

Runner dùng Vite để bundle đúng source TypeScript vào bộ nhớ rồi gọi mã lõi trong Node, không tạo một thuật toán mô phỏng riêng. Mỗi cấu hình chạy tuần tự, có **2 warm-up và 7 mẫu đo**; warm-up bị loại khỏi thống kê. Có 6 kích thước × 2 hướng = 12 cấu hình.

Các mốc tách riêng: tính E; chuyển vị ảnh/E nếu ngang; cấp phát D/parent; điền WH trạng thái; chọn điểm cuối; truy vết; xóa seam. Tổng đo là từ đầu E đến khi hoàn thành xóa, trên cùng mẫu. Median tổng không bằng tổng các median thành phần trong mọi trường hợp.

Lưu từng mẫu, median, min/max và p95 nearest-rank. Với 7 mẫu, p95 bằng mẫu lớn nhất; số này mô tả lượt chạy, chưa phải ước lượng percentile của mọi lần sử dụng. Độ biến thiên có thể chịu tác động của JIT, GC, CPU và tác vụ hệ điều hành.

Ba kích thước được đo thêm với `LearningSession` ở 4096 pixel/nhịp, 1 warm-up và 5 mẫu. Đo này gồm xử lý phiên/snapshot đồng bộ; không gồm tạo Worker, truyền dữ liệu, hẹn giờ UI, bố trí hay vẽ màn hình. Không suy ra FPS hoặc thời gian người dùng chờ từ benchmark Node.

Môi trường và SHA-256 source được lưu trong mỗi báo cáo. Khi source hoặc fixture liên quan thay đổi, kết quả cũ cần được đánh dấu chưa xác nhận trên bản mới. Script tổng hợp kiểm tra fingerprint trước khi viết đánh giá.

## 7. Tiêu chí nghiệm thu

- Typecheck, 37 ca regression và production build qua.
- 52 ca hướng khớp toàn bộ E/D/parent/seam/cost và các lượt xóa đã quy định.
- 9 ca sai bị từ chối; 5 kiểm tra biến đổi và 31 mục integrity qua.
- 33 ca UI có trạng thái rõ, kết quả và ảnh chụp; không có lỗi runtime trong luồng được chạy.
- Khung DP/mã/chi tiết dao động không quá 1 pixel khi xem seam ở hai viewport đo.
- Báo cáo lỗi phân biệt lỗi sản phẩm, lỗi script và lỗi môi trường. Không chuyển FAIL thành PASS khi chưa có lần kiểm tra lại hoặc chỉ giảm tiêu chí.

## 8. Kiểm tra thủ công chưa chạy

| ID | Kịch bản | Tiêu chí | Trạng thái |
|---|---|---|---|
| MAN-01 | Cọ/tẩy/zoom trên thiết bị cảm ứng thật | Nét đúng pixel, không cuộn trang ngoài ý muốn | NOT_RUN |
| MAN-02 | Firefox và Safari | Luồng input → DP → seam → xuất hoạt động | NOT_RUN |
| MAN-03 | Người dùng đọc một quyết định DP và giải thích parent | Đọc được E, D tiền nhiệm, chosen và thời điểm ghi | NOT_RUN |
| MAN-04 | Ảnh thực tế có khuôn mặt, đường thẳng và nhiều vật thể | Ghi nhận biến dạng, giới hạn và tác động mask | NOT_RUN |

Kiểm tra tự động Chrome không thay thế các kiểm tra trên. Bộ tổng hợp giữ chúng tách khỏi số PASS.
