# Bộ QA và thực nghiệm

Bộ này kiểm tra tính đúng đắn, khả năng quan sát DP và workflow của ứng dụng. Dữ liệu đầu vào, oracle và kết quả thực nghiệm được lưu cùng dự án để bàn giao.

## 1. Cài đặt và chạy

Yêu cầu Node.js từ 20 trở lên, Python từ 3.10 trở lên, Chrome và dependency npm của ứng dụng.

```powershell
python -m pip install -r qa/requirements.txt
npm.cmd run qa:data
npm.cmd run qa:gates
npm.cmd run qa:run
```

`qa:data` tạo lại dữ liệu xác định từ seed và oracle Python; có thể mất khoảng một phút tùy máy. Nếu dùng nguyên bộ dữ liệu bàn giao, có thể bỏ bước này. `qa:gates` chạy typecheck, Vitest và production build, lưu exit code và log. `qa:run` đối chiếu dữ liệu và đo thời gian. Chạy benchmark khi không đồng thời chạy build hoặc bộ QA trình duyệt.

## 2. Kiểm tra trình duyệt

Mở Vite trong một terminal:

```powershell
npm.cmd run dev -- --port 5173 --strictPort
```

Mở một Chrome riêng, sử dụng thư mục profile dành cho QA. Trên Windows:

```powershell
$qaProfile = Join-Path $env:TEMP 'seam-standard-qa'
Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--disable-gpu','--remote-debugging-port=9238',"--user-data-dir=$qaProfile",'http://127.0.0.1:5173/' -WindowStyle Hidden
npm.cmd run qa:browser
```

Nếu Chrome nằm ở vị trí khác, đổi đường dẫn executable. Có thể truyền cổng/URL khác:

```powershell
python qa/browser.py --port 9238 --url http://127.0.0.1:5173/
```

Script điều khiển tab theo URL này và thay đổi ảnh/trạng thái trong tab. Cần dùng profile/tab riêng cho kiểm tra. Script không tự tải dependency hoặc tự khởi động Vite/Chrome. File tải tạm nằm trong thư mục temp hệ điều hành; PNG hoàn tất được chép về kết quả QA. Vite bỏ qua `qa/results` và `testcases` để không theo dõi các artifact đang ghi.

Khi các lượt chạy kết thúc:

```powershell
npm.cmd run qa:report
```

Lệnh này cập nhật tài liệu từ kết quả đã lưu và kiểm tra fingerprint. Chỉ tạo ZIP tổng hợp khi gọi `python qa/report.py --bundle`; bộ nộp sạch dùng `python tools/package_submission.py`.

## 3. Cấu trúc và đầu ra

| Đường dẫn | Nội dung |
|---|---|
| `testcases/manifest.json` | ID, kích thước, pattern, seed, mask và hash dữ liệu |
| `testcases/data` | Byte RGBA, mask và mảng E quy định cho ca kiểm tra lõi DP |
| `testcases/images`, `testcases/masks` | PNG/JPEG cho upload và ảnh mask để đối chiếu |
| `testcases/expected` | Seam/cost từng hướng, oracle đầy đủ và hash sau xóa |
| `testcases/invalid` | File không hỗ trợ, PNG hỏng, file vượt 12 MB |
| `qa/results/correctness.json` | Kết quả từng ID, toàn bộ kiểm tra E/D/parent và xóa lặp |
| `qa/results/benchmark.json`, `benchmark.csv` | Mẫu thời gian thô và thống kê theo công đoạn |
| `qa/results/instruction-trace.json` | Trace thao tác thật trên ca IMG-04 |
| `qa/results/ui.json`, `screenshots`, `downloads` | Kết quả trình duyệt, ảnh chụp và PNG xuất |
| `qa/results/gates.json`, `unit.json`, `*.log` | Typecheck, Vitest, build và log |
| `docs/testing/test_plan.md`, `docs/testing/testcase_catalog.md`, `docs/testing/evaluation.md` | Thiết kế kiểm thử, danh mục ca và đánh giá |

`ui-progress.json` là checkpoint tiến độ, không phải báo cáo thành công hoàn chỉnh. `ui-first-attempt.json` và log lỗi đầu ghi nhận lượt bị môi trường Vite gián đoạn; trạng thái chốt lấy từ `ui.json` và được kiểm tra fingerprint trong `qa:report`.

## 4. Quy tắc diễn giải

- 26 dataset là 26 đầu vào; mỗi đầu vào được kiểm tra hai hướng. 97 mục của correctness gồm 31 mục integrity (26 dataset và 5 file UI), 52 mục theo hướng, 9 ca lõi sai và 5 kiểm tra biến đổi đầu vào. Không gọi chúng là 97 ảnh.
- Ca `DP-*` đưa E quy định trực tiếp vào lõi để kiểm tra phép truy hồi. PNG đi kèm không đại diện cho E quy định; không upload PNG này rồi kỳ vọng cost của ca DP. Ca `IMG-*` tính E thật từ RGB và dùng cho demo/UI.
- Mask trong fixture được runner nạp trực tiếp. Ứng dụng chỉ upload ảnh, không có chức năng nhập file mask. Khi kiểm tra thủ công cần tô/bật mask theo ảnh mask hoặc tọa độ mô tả.
- Oracle nhỏ vét cạn; oracle lớn là implementation Python riêng của cùng recurrence. Kết quả còn được kiểm tra bằng bất biến, biến đổi đầu vào và hash ảnh/mask sau xóa.
- Benchmark Node đo mã thuật toán thực, không đo độ trễ Worker, lịch 32/220 ms, render UI hoặc FPS.
- `PASS` chỉ áp dụng cho tiêu chí và dữ liệu đã chạy. Không suy ra coverage mã nguồn 100%, chất lượng thẩm mỹ hay khả năng chạy trên mọi trình duyệt.

## Bố cục bộ bàn giao cuối

Trong checkout, dữ liệu ở testcases/. Trong bộ bàn giao, chỉ giữ một bản ở Testcase/testcases bên cạnh Source_code; qa/paths.py và qa/run.mjs tự tìm vị trí này. Chạy các lệnh QA từ Source_code/seam_carving_visualizer như bình thường. Ca UI-34 kiểm tra dịch cửa sổ khi DP dừng và tự theo pixel khi có bước mới.
