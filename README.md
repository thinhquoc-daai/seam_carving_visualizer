# DP Lab — trực quan quy hoạch động trên ảnh

[Tài liệu](docs/README.md) · [Báo cáo](docs/report/README.md) · [Video](media/video_demo.mp4) · [Tổ chức và bộ nộp](docs/organization.md)

Source ứng dụng, testcase và báo cáo được giữ trong repo. Video bàn giao là `media/video_demo.mp4`; model, giọng đọc rời, clip nháp và công cụ dựng video chỉ giữ cục bộ. `tools/package_submission.py` tạo bốn thư mục bàn giao và kiểm tra giới hạn 400 MB.

Ứng dụng web cho đồ án CS112, tập trung vào **quan sát lần chạy Seam Carving bằng quy hoạch động trên ảnh thật**. Ảnh được xử lý trong trình duyệt, không gửi lên máy chủ. Giao diện dùng React, TypeScript, Vite, Canvas và Web Worker.

## Chạy local

Yêu cầu Node.js 20 trở lên và npm. Trong thư mục này:

```powershell
npm install
npm run dev
```

Mở URL Vite in ra (mặc định `http://127.0.0.1:5173`). Trên PowerShell bị chặn script `npm.ps1`, dùng `npm.cmd` thay cho `npm`.

Kiểm tra: `npm run typecheck`, `npm test`, `npm run build`.

## Sử dụng

Giao diện tập trung vào lần chạy `DpStepper.step()`: đọc D tiền nhiệm, chọn min, ghi D và parent, chọn điểm cuối và truy vết seam. Các chức năng ảnh nằm trong phần **Thao tác Seam Carving** bên dưới ảnh.

1. Chọn ảnh mẫu hoặc upload PNG/JPEG tối đa 12 MB. Cạnh dài hơn 640 px được thu về 640 px; mọi tọa độ và giá trị DP dùng ảnh làm việc này.
2. Worker chuẩn bị E từ RGB. Khi sẵn sàng, E có đầy đủ nhưng số ô DP đã tính bằng 0. Khung mã chờ ở đoạn `DpStepper.step()` và không tô sáng dòng chưa chạy.
3. Mặc định **Từng dòng lệnh**: bấm **Bước tiếp** để thực hiện một thao tác thật trong lõi DP. **Chạy lượt này** tự lặp; có thể tạm dừng và tiếp tục. Khung mã luôn hiện dưới điều khiển, tô sáng và tự cuộn tới dòng vừa chạy. Quan sát đọc tiền nhiệm, kiểm tra min, ghi best/chosen, D/parent và truy vết.
4. Bấm **Xem DP chọn đường trên ảnh** để tính nhanh các pixel trước điểm quan sát rồi dừng ngay trước pixel đó. Chạm ảnh để chọn điểm khác; mặc định là giữa ảnh. Bấm **Bước tiếp** hoặc **Chạy lượt này** để xem quyết định tại pixel đã chọn theo từng dòng. Chọn **Làm lại** nếu muốn chạy lại từ ô đầu tiên.
5. Bảng quyết định phân biệt tiền nhiệm chưa đọc, đang xét, chosen tạm thời, D đã ghi và parent đã lưu. Giá trị best thay đổi theo các phép so sánh thật; D và parent chỉ xuất hiện khi lõi thực sự ghi chúng. Đường xanh lấy từ parent đã lưu; đường vàng trước khi ghi parent là phương án từ chosen hiện tại, sau khi ghi là đường tối ưu đến pixel đó. Khi hoàn tất truy vết mới có seam đầy đủ.
6. Chọn **DP dọc** hoặc **DP ngang** để đổi hướng. **Xem pixel / Cọ vẽ / Tẩy**, cỡ cọ và zoom nằm ngay trên ảnh. Thay đổi ảnh, mask hoặc hướng tạo phiên DP mới. Zoom và cỡ cọ vẫn tính theo pixel ảnh.

Bấm **Ví dụ bảo vệ điểm ảnh** ở vùng đầu vào để chạy bốn lượt trên cùng ảnh IMG-05: chưa bảo vệ, bảo vệ (2,2), xóa seam giữ pixel và mask chặn cả hàng. Bảng đối chiếu chỉ ghi kết quả sau khi Worker chạy thật; sau xóa, thông báo giữ pixel đối chiếu RGBA và mask của ảnh mới. Xem [kịch bản](docs/reference/demo.md) và [video có lời thuyết minh đầy đủ](media/video_demo.mp4).

Kết quả DP gồm seam và tổng năng lượng tối thiểu. Trình diễn thủ công và **Xem một seam** giữ nguyên kích thước ảnh. **Xóa một seam** và **Thu nhỏ đến đích** xóa chính seam vừa được trực quan hóa; mỗi lần xóa tạo ảnh mới, chuẩn bị lại E và chạy lại DP. Có thể tạm dừng, tiếp tục, hủy, reset về ảnh gốc, tải PNG và mở bảng so sánh ảnh gốc / Seam Carving / co giãn / cắt giữa. Lịch sử ghi kích thước, chi phí seam và số pixel E/DP thật của từng lượt.

Cọ và tẩy hiển thị trực tiếp trên lớp mask riêng khi kéo; khi kết thúc nét mới đồng bộ mask và tạo phiên DP mới. Bảng D hiển thị cửa sổ 6 × 5 pixel thật. Mã, biến hiện tại và quyết định DP dùng cùng bước tính và giữ kích thước ổn định. Trên mobile, phần DP xuất hiện ngay sau ảnh, trước các tác vụ ảnh phụ.

Chọn chế độ pixel/nhịp để chạy nhanh trên ảnh lớn: một nhịp thực hiện nhiều thao tác nên UI chỉ hiển thị bước cuối của nhịp. **Xem một seam**, **Xóa một seam** và **Thu nhỏ đến đích** tự chọn 4096 pixel/nhịp. Có thể đổi về từng dòng trong lượt chạy để quan sát chi tiết. Chế độ từng dòng dừng thuật toán tại các thao tác được gắn điểm dừng trong generator của `DpStepper`, không tính trước rồi phát lại mã. Có thể đổi chế độ giữa lần chạy; thao tác đang dở được hoàn tất trên cùng trạng thái D/parent. Đây là truy vết các thao tác của lõi DP, không phải debugger từng câu lệnh JavaScript.

Thanh quy trình phản ánh bước hiện tại: E từ RGB → DP ghi D/parent → chọn điểm cuối → truy vết → xóa seam. E là đầu vào của DP; chức năng Energy hiển thị được ngay sau khi chuẩn bị đầu vào, trước khi có seam. DP tính trên toàn ảnh; lưới 6 × 5 chỉ là cửa sổ quan sát.

## Cấu trúc

- `src/core.ts`: năng lượng, DP và truy vết, chuyển vị, xóa seam.
- `src/learningSession.ts`, `src/lessonWorker.ts`, `src/ImageLearningLab.tsx`, `src/sourceTrace.ts`: tính và hiển thị từng bước năng lượng, DP, truy vết cùng các dòng mã đang chạy trên ảnh hiện tại.
- `src/geometry.ts`: đổi tọa độ cọ từ canvas đã zoom/cuộn về pixel ảnh.
- `src/App.tsx`: quản lý đầu vào ảnh/mask, chọn hướng, hiển thị đường DP, chu trình xóa seam và xuất PNG.
- `src/Comparison.tsx`: so sánh ảnh gốc, Seam Carving, co giãn và cắt giữa.
- `src/DecisionStep.tsx`: hiển thị cùng trạng thái đọc, so sánh và ghi của bước thực thi hiện tại.
- `src/core.test.ts`, `src/learningSession.test.ts`, `src/sourceTrace.test.ts`, `src/execution.test.ts`, `src/decision.test.ts`, `src/geometry.test.ts`: kiểm thử thuật toán, dữ liệu trực quan hóa và tọa độ.
- `docs/reference/algorithm.md`: công thức, chứng minh, độ phức tạp, giới hạn.
- `docs/reference/demo.md`: kịch bản trình diễn.
- `docs/testing/verification.md`: kiểm tra thực tế.

Giả định: năng lượng tính trên RGB, bỏ qua alpha; pixel đã bảo vệ là cấm tuyệt đối. Mỗi khi thay đổi đầu vào, phiên tính năng lượng và DP được tạo lại.

## Bộ testcase và thực nghiệm

Bộ dữ liệu bàn giao ở `testcases/`: 26 dataset, kết quả mong đợi hai hướng, mask, các file lỗi và manifest có hash. Script QA được giữ trong `qa/` để tái chạy, gồm đối chiếu oracle Python, 33 ca trình duyệt và benchmark từng công đoạn. Chạy `npm.cmd run qa:gates`, `npm.cmd run qa:run`, `npm.cmd run qa:browser`, rồi `npm.cmd run qa:report` sau khi chuẩn bị môi trường theo [qa/README.md](qa/README.md).

- [Thiết kế testcase và thực nghiệm](docs/testing/test_plan.md)
- [Danh mục testcase](docs/testing/testcase_catalog.md)
- [Kết quả đánh giá từ dữ liệu chạy thực tế](docs/testing/evaluation.md)
- ZIP QA là tùy chọn: `python qa/report.py --bundle`. Bộ nộp sạch được tạo bằng `python tools/package_submission.py`; không kèm ZIP QA trùng dữ liệu.
