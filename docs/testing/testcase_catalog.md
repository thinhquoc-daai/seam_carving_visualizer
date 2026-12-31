# Danh mục testcase

ID và định nghĩa máy đọc nằm trong [manifest.json](../../testcases/manifest.json). Kết quả mong đợi đầy đủ nằm trong `testcases/expected`; số ở bảng dưới chỉ làm tròn để đọc. Ca DP dùng E quy định trực tiếp; ca IMG/PERF dùng E từ RGB. PNG của ca DP không đại diện cho E quy định.

## 1. Dataset và cost mong đợi

| ID | Loại / nhóm | Kích thước | Pattern | Mask | Cost dọc | Cost ngang |
|---|---|---|---|---|---:|---:|
| DP-01 | energy-grid / small | 3 × 3 | gradient | none | 3.000000 | 3.000000 |
| DP-02 | energy-grid / small | 4 × 4 | gradient | none | 4.000000 | 4.000000 |
| DP-03 | energy-grid / small | 3 × 3 | gradient | none | 0.000000 | 0.000000 |
| DP-04 | energy-grid / small | 5 × 5 | gradient | corridor | 10.000000 | 10.000000 |
| DP-05 | energy-grid / small | 4 × 4 | gradient | row | không có seam | 4.000000 |
| DP-06 | energy-grid / small | 4 × 4 | gradient | full | không có seam | không có seam |
| IMG-01 | raster / small | 1 × 1 | uniform | none | 0.000000 | 0.000000 |
| IMG-02 | raster / small | 1 × 5 | gradient | none | 1083.287589 | 179.605122 |
| IMG-03 | raster / small | 5 × 1 | gradient | none | 179.605122 | 1083.287589 |
| IMG-04 | raster / small | 3 × 3 | gradient | none | 721.362549 | 721.362549 |
| IMG-05 | raster / small | 4 × 5 | noise | none | 1255.342966 | 859.211540 |
| IMG-06 | raster / small | 5 × 4 | alpha | none | 943.616297 | 1284.153305 |
| IMG-07 | raster / small | 5 × 5 | object | center | 450.000000 | 437.602916 |
| IMG-08 | raster / small | 4 × 4 | noise | row | không có seam | 922.072014 |
| IMG-09 | raster / small | 4 × 4 | noise | column | 1118.800510 | không có seam |
| IMG-10 | raster / small | 3 × 3 | noise | full | không có seam | không có seam |
| IMG-11 | raster / medium | 16 × 12 | checker | none | 2780.503552 | 3475.629439 |
| IMG-12 | raster / medium | 64 × 48 | stripes | none | 6502.419769 | 8474.961069 |
| IMG-13 | raster / medium | 128 × 96 | object | center | 594.000000 | 384.000000 |
| IMG-14 | raster / large | 256 × 192 | noise | none | 32901.527208 | 43781.899167 |
| IMG-15 | raster / large | 640 × 400 | object | center | 598.000000 | 0.000000 |
| IMG-16 | raster / large | 640 × 640 | noise | none | 110295.655119 | 109785.171789 |
| PERF-32 | raster / performance | 32 × 32 | noise | none | 5677.907320 | 5556.747619 |
| PERF-64 | raster / performance | 64 × 64 | noise | none | 10941.027049 | 10944.337869 |
| PERF-128 | raster / performance | 128 × 128 | noise | none | 22160.284666 | 21651.441743 |
| PERF-256 | raster / performance | 256 × 256 | noise | none | 43430.288077 | 43766.034469 |

## 2. Ca lõi không hợp lệ

| ID | Thao tác | Nội dung sai | Kỳ vọng |
|---|---|---|---|
| INV-01 | grid | zero width | Ném lỗi, không trả ảnh/seam thành công |
| INV-02 | grid | energy length | Ném lỗi, không trả ảnh/seam thành công |
| INV-03 | grid | mask length | Ném lỗi, không trả ảnh/seam thành công |
| INV-04 | remove | wrong seam length | Ném lỗi, không trả ảnh/seam thành công |
| INV-05 | remove | out of range | Ném lỗi, không trả ảnh/seam thành công |
| INV-06 | remove | disconnected seam | Ném lỗi, không trả ảnh/seam thành công |
| INV-07 | remove | fractional coordinate | Ném lỗi, không trả ảnh/seam thành công |
| INV-08 | remove | protected seam | Ném lỗi, không trả ảnh/seam thành công |
| INV-09 | remove | cannot remove last column | Ném lỗi, không trả ảnh/seam thành công |

## 3. Ca trình duyệt

Tiền điều kiện chung: Vite và Chrome riêng đang chạy; fixture không bị đổi; profile QA không có công việc của người dùng. Script thực hiện reload/upload để tạo tiền điều kiện từng nhóm. Các hàm trong `qa/browser.py` là các bước tái chạy chi tiết; file kết quả chứa observed, thời lượng và ảnh chụp từng ID.

| ID | Kịch bản | Kết quả mong đợi | Kết quả mới nhất |
|---|---|---|---|
| UI-01 | Trạng thái chưa có ảnh | Các tác vụ ảnh/DP bị vô hiệu hóa | PASS |
| UI-02 | File không hỗ trợ | Thông báo chỉ PNG/JPEG | PASS |
| UI-03 | PNG hỏng | Báo lỗi, không tạo ảnh | PASS |
| UI-04 | File vượt 12 MB | Thông báo giới hạn dung lượng | PASS |
| UI-05 | Giới hạn ảnh làm việc | 800 × 600 được đổi thành 640 × 480 và có thông báo | PASS |
| UI-06 | JPEG và DP trên dữ liệu đã decode | Ảnh mở được, cost khớp vét cạn trên RGB của ảnh làm việc | PASS |
| UI-07 | Ảnh thật và khởi tạo phiên | RGB khớp input; E = 9/9, D = 0/9, chưa sáng mã | PASS |
| UI-08 | Energy trước khi có seam | Bản đồ Energy thay canvas khi E sẵn sàng | PASS |
| UI-09 | Thời điểm ghi D và parent | D ghi trước; parent chỉ hiện ở dòng ghi parent | PASS |
| UI-10 | Dừng trước pixel quan sát | 4 pixel xong, bước tiếp bắt đầu (1,1) | PASS |
| UI-11 | Quyết định theo tiền nhiệm | Đọc/so sánh/chọn/lưu khớp trạng thái Worker | PASS |
| UI-12 | Tạm dừng và tiếp tục từng dòng | Dòng sáng giữ nguyên khi dừng và đổi khi tiếp tục | PASS |
| UI-13 | Chuyển nhanh giữa bước đang dở | Cost đúng, truy vết đúng 3 pixel | PASS |
| UI-14 | DP ngang và tọa độ | Pixel (1,2) tham chiếu cột 0, không dùng tọa độ chuyển vị trên ảnh | PASS |
| UI-15 | Đổi ảnh trong khi chạy | Phiên mới 4 × 5 có D = 0, kết quả cũ không ghi đè | PASS |
| UI-16 | Cọ 1 pixel khi zoom | Bảo vệ đúng duy nhất pixel (3,3) | PASS |
| UI-17 | Tẩy theo tọa độ zoom | Pixel đã bảo vệ được bỏ khỏi mask | PASS |
| UI-18 | Xóa mask và vô hiệu hóa DP | Mask rỗng và D được khởi tạo lại | PASS |
| UI-19 | UX nét cọ liên tục | 40 move không cập nhật DOM DP; commit khởi tạo đúng một Worker | PASS |
| UI-20 | Mask chặn toàn bộ | Không có seam, cost null, thông báo bị chặn | PASS |
| UI-21 | Xem seam thật | Kích thước giữ nguyên, cost khớp oracle | PASS |
| UI-22 | Xóa một seam dọc | 15 × 12, RGB đúng, phiên mới có D = 0 | PASS |
| UI-23 | Thu nhỏ liên tiếp và lịch sử | Hai lượt tiếp đạt 13 × 12, RGB khớp và lịch sử 2 hàng | PASS |
| UI-24 | Xóa nhiều seam ngang | 16 × 9, RGB sau ba lượt khớp oracle | PASS |
| UI-25 | Kích thước đích không hợp lệ | Từ chối 0, số thập phân, bằng/lớn hơn chiều hiện tại | PASS |
| UI-26 | Tạm dừng toàn workflow | Dừng ổn định sau reply đang chờ; tiếp tục đạt đích | PASS |
| UI-27 | Hủy và reply lỗi thời | Giữ ảnh hiện tại 638 × 640, không xóa tiếp | PASS |
| UI-28 | Reset toàn bộ | Khôi phục ảnh gốc, mask và lịch sử rỗng, D = 0 | PASS |
| UI-29 | Xuất PNG | Tệp PNG thật, kích thước bằng ảnh hiện tại | PASS |
| UI-30 | Bảng so sánh | Ảnh gốc đúng size, ba phương pháp cùng kích thước đích | PASS |
| UI-31 | Responsive | Không tràn ngang ở 1440, 1024, 390 pixel | PASS |
| UI-32 | Độ ổn định khung DP | Dao động chiều cao không quá 1 pixel suốt lượt chạy | PASS |
| UI-34 | Dịch cửa sổ khi DP dừng | Giữ vùng (5,4) khi dừng; tiếp tục theo pixel khi có sự kiện mới | PASS |
| UI-33 | Lỗi JavaScript | Không có Runtime.exceptionThrown trong workflow | PASS |

## 4. Tiêu chí so sánh và phần chưa chạy

Quy tắc dung sai, oracle, bất biến và ma trận yêu cầu ở [test_plan.md](test_plan.md). Kết quả máy đọc ở `qa/results/correctness.json` và `ui.json`. MAN-01…MAN-04 chưa chạy; không cộng vào số PASS. Kiểm thử Chrome ở 390 pixel chỉ kiểm tra responsive, chưa đại diện cho thiết bị cảm ứng.

