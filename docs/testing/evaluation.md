# Thực nghiệm và kết quả đánh giá

## 1. Phạm vi và mốc kết quả

Kết quả được tổng hợp từ các file máy đọc, không điền số liệu benchmark bằng tay. Mốc correctness/benchmark: **2026-10-06T12:51:07.202Z**; mốc UI: **2026-10-06T12:50:14Z** (UTC). Fingerprint source, manifest và input UI đã đối chiếu với bản hiện tại trước khi tạo tài liệu.

Mục tiêu đánh giá: thuật toán tìm seam đúng, trạng thái từng bước trung thực, xóa seam/mask nhất quán và workflow thao tác sử dụng được. Các phép kiểm tra hình ảnh xác nhận pixel/kích thước; chưa chấm chất lượng thẩm mỹ hoặc mức độ bảo toàn ngữ nghĩa vật thể.

## 2. Môi trường

| Thành phần | Giá trị ghi nhận |
|---|---|
| OS | Windows_NT 10.0.26300 / x64 |
| CPU | Intel(R) Core(TM) Ultra 7 255H |
| CPU logic / RAM hệ thống | 16 / 31.37 GiB |
| Node | v24.21.0 |
| Python QA | 3.14.7 |
| Trình duyệt | Chrome/154.0.8037.59 |
| Viewport | 1440 × 1000; 1024 × 1000; 390 × 1000, DPR 1 |

Không đo peak memory của thuật toán hoặc FPS. Các dependency và công thức bộ dữ liệu được lưu trong lockfile, `qa/requirements.txt` và manifest.

## 3. Tổng hợp kết quả

| Nhóm | Qua / tổng | Không qua |
|---|---:|---:|
| Regression Vitest | 37/37 | 0 |
| Ca hướng trên 26 dataset | 52/52 | 0 |
| Đầu vào lõi sai | 9/9 | 0 |
| Biến đổi đầu vào | 5/5 | 0 |
| Integrity | 31/31 | 0 |
| Tổng runner dữ liệu | 97/97 | 0 |
| UI Chrome | 33/33 | 0 |
| Kiểm tra thủ công MAN-01…MAN-04 | NOT_RUN | Chưa kết luận |

Typecheck: PASS. Production build: PASS. Kết luận đối với **phạm vi tự động đã chạy**: **ĐẠT**. Không suy ra coverage source 100% hoặc toàn bộ bộ nộp đã hoàn thiện.

Mọi E/D/parent của 52 ca hướng đã được đối chiếu, không chỉ cost cuối. Các ca IMG có tối đa ba lượt xóa được đối chiếu cost/seam và hash RGBA/mask mới. Oracle nhỏ vét cạn; oracle lớn cùng recurrence được cài riêng trong Python, kèm kiểm tra bất biến và biến đổi.

## 4. Thời gian thực hiện

Mỗi cấu hình có 2 warm-up bị loại, 7 mẫu đo tuần tự. Bảng dùng ms và median; p95 dùng nearest-rank nên với 7 mẫu bằng mẫu lớn nhất. Tổng gồm E, chuyển vị, cấp phát, DP, chọn điểm cuối, truy vết và xóa. File CSV còn có mốc chuyển vị/cấp phát/chọn điểm cuối; JSON lưu từng mẫu thô và min/max.

| Dataset | Hướng | Kích thước | Pixel | E | Điền D | Truy vết | Xóa | Tổng median | Tổng p95 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| PERF-32 | Dọc | 32 × 32 | 1,024 | 0.010 | 0.294 | 0.006 | 0.061 | 0.519 | 1.239 |
| PERF-32 | Ngang | 32 × 32 | 1,024 | 0.009 | 0.266 | 0.005 | 0.067 | 0.383 | 0.701 |
| PERF-64 | Dọc | 64 × 64 | 4,096 | 0.033 | 0.794 | 0.009 | 0.088 | 0.947 | 2.528 |
| PERF-64 | Ngang | 64 × 64 | 4,096 | 0.044 | 0.679 | 0.008 | 0.257 | 1.123 | 1.627 |
| PERF-128 | Dọc | 128 × 128 | 16,384 | 0.158 | 2.692 | 0.018 | 0.355 | 3.394 | 4.234 |
| PERF-128 | Ngang | 128 × 128 | 16,384 | 0.166 | 2.512 | 0.018 | 1.194 | 4.765 | 6.293 |
| PERF-256 | Dọc | 256 × 256 | 65,536 | 0.722 | 10.719 | 0.049 | 1.362 | 13.296 | 17.302 |
| PERF-256 | Ngang | 256 × 256 | 65,536 | 0.485 | 10.933 | 0.032 | 3.868 | 17.221 | 19.164 |
| IMG-15 | Dọc | 640 × 400 | 256,000 | 2.835 | 51.787 | 0.150 | 6.548 | 61.675 | 75.565 |
| IMG-15 | Ngang | 640 × 400 | 256,000 | 3.651 | 55.116 | 0.240 | 20.566 | 102.419 | 162.932 |
| IMG-16 | Dọc | 640 × 640 | 409,600 | 9.381 | 101.768 | 0.202 | 14.606 | 121.853 | 187.170 |
| IMG-16 | Ngang | 640 × 640 | 409,600 | 5.633 | 100.527 | 0.210 | 33.357 | 155.353 | 187.781 |

![Thời gian điền DP đo trên nhiễu xác định](../../qa/results/dp-timing.png)

Biểu đồ chỉ dùng nhóm PERF cùng cách tạo nhiễu và không mask. IMG-15 có mask và pattern khác, nên không dùng trực tiếp để kết luận tỷ lệ tăng thời gian theo kích thước của nhóm PERF. Chuyển vị và xóa ngang thêm công việc sao chép ảnh; số đo cụ thể có thể biến thiên bởi JIT/GC và hệ điều hành. Phân tích Θ(WH) của lõi nằm trong `algorithm.md`; một lượt benchmark trên một máy chưa tự chứng minh độ phức tạp.

### Chi phí phiên trực quan chạy nhanh, chưa gồm UI

| Dataset | Kích thước | Số mẫu sau warm-up | Median LearningSession (ms) |
|---|---|---:|---:|
| PERF-64 | 64 × 64 | 5 | 3.241 |
| PERF-256 | 256 × 256 | 5 | 50.489 |
| IMG-15 | 640 × 400 | 5 | 184.364 |

Đo phiên gồm tính E, chạy D và tạo dữ liệu snapshot theo 4096 pixel/nhịp. Không gồm truyền Worker, lịch 32/220 ms, React/Canvas, thời gian đọc của người dùng hoặc FPS. Do đó thời gian trình diễn trên UI sẽ khác thời gian lõi.

## 5. Trực quan và UX

- UI-07 xác nhận RGB opaque upload trùng fixture, E có đủ trong khi D = 0 và mã chưa sáng.
- UI-09…UI-14 kiểm tra thời điểm ghi D/parent, tiền nhiệm, điểm quan sát, tạm dừng mã, đổi chế độ và tọa độ ngang.
- UI-16…UI-19 kiểm tra cọ 1 pixel khi zoom, tẩy, clear mask và một lần tạo Worker sau nét kéo. Đo mutation DOM không đại diện toàn bộ số render React.
- UI-22…UI-24 kiểm tra cả byte RGB sau xóa ở hai hướng; UI-26…UI-28 kiểm tra pause/resume/cancel/reset và reply lỗi thời.
- UI-29 kiểm tra PNG tải thật, signature, kích thước và hash. UI-30 kiểm tra canvas so sánh cùng kích thước đích.
- UI-31 kiểm tra tràn ngang. UI-32 lấy mẫu chiều cao mỗi 20 ms ở desktop/mobile; các số đo nằm trong `ui.json`. Đây là đo một lượt workflow, không phải đánh giá UX của người dùng.

## 6. Lỗi phát hiện và kiểm tra lại

| ID | Phân loại | Hiện tượng | Xử lý | Trạng thái |
|---|---|---|---|---|
| DEF-01 | UI, Medium | Notice giảm ảnh nằm trong details đóng; checkVisibility=false | Đưa notice ra ngoài details; UI-05 kiểm tra cả nội dung và khả năng hiển thị | FIXED_VERIFIED |
| ENV-01 | Môi trường QA, Medium | Vite dừng do EBUSY khi watch PNG đang tải/chép trên Windows | Tải tạm ngoài workspace và bỏ qua thư mục artifact trong watcher | FIXED_VERIFIED |

`rescale-before.json` và ảnh DEF-01-before lưu bằng chứng trước sửa. `ui-first-attempt.json` ghi một lượt có 30/33 qua, ba ca sau xuất PNG bị server dừng; các FAIL đó là gián đoạn môi trường. `vite-first-error.log` lưu lỗi watcher; kết quả chốt lấy từ lượt chạy lại `ui.json`.

Script QA cũng được chỉnh khi phát hiện selector sai dấu nháy, Infinity bị chuyển thành null khi qua JSON, và phép kiểm tra text trong details đóng chưa kiểm tra khả năng nhìn thấy. Các lỗi script không được tính thành lỗi thuật toán; tiêu chí được sửa để phản ánh hành vi cần xác minh rồi chạy lại.

## 7. Hạn chế và phần chưa kết luận

- Chỉ đo trên một máy và một Chrome headless. Các ca cảm ứng thật, Firefox/Safari, đánh giá mức dễ hiểu và ảnh thực tế ở MAN-01…MAN-04 chưa chạy.
- Chưa có kiểm thử accessibility đầy đủ, FPS, peak memory, file màu/EXIF đa dạng hoặc stress hàng trăm seam.
- Dữ liệu chủ yếu tổng hợp, từ 1 × 1 đến 640 × 640. Kiểm tra ảnh upload 800 × 600 xác nhận giới hạn working image, không benchmark DP trên ảnh 800 × 600 ở UI.
- Chưa đo code coverage. Truy vết yêu cầu không đồng nghĩa bao phủ mọi nhánh hoặc mọi dữ liệu.
- UI nhanh hiển thị bước cuối mỗi nhịp; chế độ từng dòng mới quan sát từng checkpoint DP. E được chuẩn bị trước DP.
- Tối ưu cost seam hiện tại không bảo đảm chuỗi xóa tối ưu toàn cục hoặc bảo toàn ý nghĩa vật thể.

## 8. Bằng chứng và cách tái chạy

Xem [thiết kế](test_plan.md), [danh mục](testcase_catalog.md), [hướng dẫn QA](../../qa/README.md), `qa/results/correctness.json`, `benchmark.json`, `benchmark.csv`, `instruction-trace.json`, `ui.json`, `gates.json`, `unit.json`, `findings.json` và ảnh chụp từng ID. Bundle ZIP gồm dataset, script và kết quả; cần source của ứng dụng để tái chạy runner.

**Công bố công cụ:** Bộ sinh dữ liệu, script QA và tài liệu đánh giá được trợ lý Codex hỗ trợ xây dựng và thực hiện trong workspace theo yêu cầu của sinh viên. Kết quả trên là dữ liệu chạy thực tế, chưa phải hoạt động kiểm thử độc lập do sinh viên tự thực hiện hoặc một đội QA bên ngoài chứng nhận.

