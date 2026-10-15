# Tường thuật quá trình phát triển và sử dụng AI

**Đề tài:** Trực quan hóa tương tác thuật toán Seam Carving với vùng bảo vệ do người dùng lựa chọn  
**Học phần:** Phân tích và Thiết kế thuật toán — CS112  
**Mốc hiện trạng được mô tả:** 06/10/2026

Đây là bản tường thuật lịch sử trước khi chuẩn hóa bộ QA và hoàn thiện video. Các nhận xét “chưa có benchmark”, “chưa có harness” hoặc sản phẩm còn thiếu ở phần cuối thuộc mốc đó. Diễn tiến QA, thuyết minh, video và báo cáo sau này được bổ sung trong chương 6–9 của `report.md`; kết quả thực nghiệm nằm trong `evaluation.md`. Không dùng các nhận xét lịch sử này làm kết luận hiện trạng sau QA.

## 1. Phạm vi và căn cứ của bản tường thuật

Bản tường thuật trình bày quá trình hình thành yêu cầu, xây dựng chức năng, phát hiện sai lệch và hoàn thiện demo Seam Carving. Nội dung tập trung vào cách sử dụng AI trong từng công đoạn, kết quả nhận được, phản hồi của sinh viên và bằng chứng kiểm chứng sau chỉnh sửa.

Căn cứ gồm yêu cầu khởi tạo dự án, các trao đổi tiếp theo của sinh viên với trợ lý AI, ghi chú lưu từ phiên phát triển ban đầu, mã nguồn hiện tại, các file kiểm thử và kết quả xác minh trong `docs/testing/verification.md`. Các đặc điểm của bản hiện tại được đối chiếu với source; ghi chú lịch sử được dùng cho diễn tiến khởi tạo. [Phụ lục prompt](ai_prompt_log.md) trình bày các yêu cầu đã chuẩn hóa về vai trò, nhiệm vụ, ràng buộc và tiêu chí kiểm tra. Các đoạn yêu cầu dưới đây cũng là bản biên tập, không phải nguyên văn đã gửi. Kết quả mô tả thuộc các lượt triển khai đã có; các giai đoạn không được coi là những phiên bản có mã commit riêng.

Trong quá trình này, sinh viên xác định mục tiêu và luôn mở preview, chạy lại các workflow liên quan sau mỗi lần AI triển khai. Việc kiểm tra thao tác, dữ liệu hiển thị và kết quả giúp sinh viên đưa ra phản hồi để điều chỉnh. Trợ lý AI hỗ trợ phân tích, viết và sửa mã, soạn tài liệu, chạy kiểm thử và thao tác trình duyệt trong workspace. Preview của sinh viên được phân biệt với các phép kiểm thử tự động do trợ lý thực hiện.

## 2. Công cụ và phạm vi sử dụng AI

### 2.1. Công cụ AI

Công cụ được sử dụng là **Codex**, một trợ lý lập trình có khả năng đọc tài liệu, thao tác mã nguồn, chạy lệnh và kiểm tra ứng dụng trong workspace. Người thực hiện xác nhận đã sử dụng **GPT 6.1 Sol** và **GPT 6 Astra**. Thông tin này xác định các model được dùng trong quá trình phát triển; không gán từng model cho một prompt hoặc giai đoạn cụ thể khi không có lịch sử xác nhận.

Sinh viên tương tác bằng ngôn ngữ tự nhiên, chủ yếu bằng tiếng Việt. Prompt ban đầu giao nhiệm vụ xây dựng ứng dụng hoạt động, kiểm thử và chuẩn bị tài liệu. Các prompt sau thu hẹp mục tiêu, đặt câu hỏi về DP và phản hồi về hành vi thực tế của giao diện.

Theo yêu cầu cải thiện UI, quá trình phát triển có sử dụng skill `design-taste-frontend` làm hướng dẫn thiết kế. Skill cung cấp quy tắc đánh giá và điều chỉnh giao diện; phần triển khai vẫn được thực hiện bằng mã frontend trong dự án.

### 2.2. Công nghệ của sản phẩm

| Công nghệ/công cụ | Vai trò trong dự án |
|---|---|
| React và React DOM | Tổ chức giao diện, điều khiển và trạng thái ứng dụng |
| TypeScript | Mô tả dữ liệu ảnh, seam, sự kiện thực thi và kiểm tra kiểu |
| Vite | Chạy ứng dụng local, nạp mã nguồn dạng văn bản và tạo production build |
| HTML Canvas | Hiển thị ảnh, mask, vùng đang xử lý và đường seam |
| Web Worker | Thực thi phiên tính bên ngoài luồng giao diện |
| Vitest | Kiểm thử lõi thuật toán, dữ liệu trực quan và ánh xạ tọa độ |
| PowerShell và npm | Chạy lệnh cài đặt, typecheck, test và build |
| Python và Chrome headless | Hỗ trợ tự động hóa kiểm tra giao diện qua Chrome DevTools Protocol |

Danh sách dependency và ràng buộc phiên bản được ghi trong `package.json`; phiên bản cài đặt cụ thể được lưu trong `package-lock.json`. Lõi tìm seam được cài bằng TypeScript trong `src/core.ts`, không dùng thư viện giải seam có sẵn.

AI được sử dụng trong cả phân tích yêu cầu, xây dựng và sửa mã, thiết kế UI, viết kiểm thử, kiểm tra trình duyệt và soạn tài liệu. Trong bản ứng dụng hiện tại, việc tính năng lượng và tìm seam được thực hiện cục bộ bằng mã thuật toán; xử lý ảnh không gọi mô hình AI hoặc API bên ngoài.

## 3. Hình thành yêu cầu và xây dựng phiên bản đầu

### 3.1. Yêu cầu khởi tạo

Yêu cầu khởi tạo được chuẩn hóa như sau:

> Đóng vai kỹ sư phần mềm phụ trách demo CS112. Xây dựng và kiểm chứng ứng dụng Seam Carving có giao diện, nhập dữ liệu, quan sát từng bước và xem kết quả. Tách lõi thuật toán khỏi UI; dữ liệu minh họa phải lấy từ lần chạy thực. Bàn giao mã nguồn, hướng dẫn chạy và bằng chứng kiểm thử để trình diễn và giải thích thuật toán.

Prompt quy định React, TypeScript, Vite và Canvas; xử lý ảnh trong trình duyệt; upload PNG/JPEG; tối thiểu ba ảnh mẫu; seam dọc/ngang; mask bảo vệ cứng; xem và xóa seam; điều khiển chạy; xuất PNG; so sánh; tài liệu và kiểm thử. Mảng năng lượng, DP, parent và seam hiển thị phải lấy từ thuật toán thực. Yêu cầu ban đầu còn có một chế độ lưới nhỏ để sửa năng lượng và quan sát DP, dùng chung lõi với xử lý ảnh.

### 3.2. Kết quả AI tạo ra

AI xây dựng dự án trong `seam_carving_visualizer`, tách lõi tính năng lượng, DP, chuyển vị và xóa seam khỏi giao diện. Ba ảnh mẫu SVG được tạo để ứng dụng có thể chạy ngay. Các chức năng ảnh và tài liệu tiếng Việt được bổ sung cùng bộ kiểm thử ban đầu.

Cách tổ chức này tạo điều kiện kiểm tra thuật toán mà không cần mở UI. Các hàm tính năng lượng, tìm seam và xóa seam có thể nhận dữ liệu nhỏ do kiểm thử tạo ra. Ở giao diện, người dùng có thể đưa ảnh vào, tác động bằng mask và quan sát kết quả.

### 3.3. Vấn đề của cách diễn giải yêu cầu ban đầu

Sinh viên nhận thấy chế độ học hiển thị một ma trận riêng, chưa đồng bộ với ảnh upload. Lưới đó có thể dùng cùng `DpStepper`, nhưng đầu vào của nó khác đầu vào ảnh đang xử lý. Do đó, nó chưa chứng minh được DP đang làm gì trên chính tấm ảnh người dùng đưa vào.

Đây là một thay đổi yêu cầu có ý nghĩa: từ chế độ lưới năng lượng độc lập trong prompt ban đầu sang cửa sổ quan sát dữ liệu ảnh thật. Kết quả AI ban đầu phải được điều chỉnh theo mục tiêu cụ thể hơn mà sinh viên nêu sau khi sử dụng demo.

## 4. Đồng bộ ảnh, mask và pixel; bổ sung zoom

### 4.1. Phản hồi và prompt chỉnh sửa

Yêu cầu đồng bộ được chuẩn hóa như sau:

> Đồng bộ chế độ học với ảnh làm việc hiện tại: RGB, mask, năng lượng, bảng DP, parent và seam phải cùng nguồn dữ liệu. Cửa sổ pixel chỉ giới hạn vùng quan sát. Kiểm tra vị trí chọn và vùng bảo vệ trên ảnh thật, kể cả khi zoom hoặc cuộn.

Đồng thời, sinh viên đề nghị zoom in/out để vẽ vùng bảo vệ dễ hơn và tiếp tục phản hồi rằng phần quan sát ảnh thật chưa khớp hoàn toàn với ảnh.

### 4.2. Chỉnh sửa của AI

AI thay phần lưới độc lập bằng `ImageLearningLab`, lấy RGB, mask, E, D, parent và seam từ ảnh làm việc. Ở bản hiện tại, cửa sổ hiển thị tối đa **6 × 5 pixel**; DP vẫn tính trên toàn ảnh. Vùng quan sát có thể di chuyển theo pixel được chọn hoặc pixel đang xử lý.

Ảnh làm việc có thể được giảm về cạnh dài tối đa 640 pixel theo giới hạn của ứng dụng. Mọi giá trị và tọa độ trực quan thuộc ảnh làm việc này. Điều này cần được nêu rõ khi so sánh với ảnh upload có độ phân giải lớn hơn.

Chức năng zoom được bổ sung cùng ánh xạ tọa độ canvas về pixel ảnh trong `src/geometry.ts`. Với chiều ngang, phép đổi tọa độ dựa trên vị trí chuột trong hình chữ nhật hiển thị và tỷ lệ giữa độ rộng dữ liệu ảnh với độ rộng canvas trên màn hình. Cỡ cọ được hiểu theo pixel ảnh để thao tác bảo vệ nhất quán khi zoom.

### 4.3. Kiểm chứng và bài học

Kiểm thử tọa độ kiểm tra việc chọn cùng pixel khi ảnh được zoom hoặc cuộn. Kiểm tra trình duyệt đối chiếu vùng quan sát, mask và trạng thái thuật toán. Khi đổi ảnh, mask hoặc hướng, phiên cũ phải bị vô hiệu hóa để không dùng kết quả từ đầu vào trước đó.

Giai đoạn này làm rõ rằng tái sử dụng cùng một hàm thuật toán chưa đủ để đồng bộ demo. Cần thống nhất cả nguồn dữ liệu, trạng thái xử lý và hệ tọa độ.

## 5. Làm rõ nhiệm vụ DP và workflow xóa seam

### 5.1. Các câu hỏi điều chỉnh nhận thức về bài toán

Sinh viên yêu cầu làm rõ nhiệm vụ của DP, thời điểm chạy, quan hệ với năng lượng RGB và việc tính lại sau xóa. Yêu cầu được chuẩn hóa như sau:

> Trực quan hóa quá trình DP trên ảnh đầu vào thực. Phân biệt chuẩn bị năng lượng với tìm seam và xóa seam; tại mỗi pixel thể hiện tiền nhiệm, phép so sánh, chi phí được ghi và quyết định lưu. Cho phép đối chiếu các trạng thái đó với đường đi và ảnh sau xóa.

Những câu hỏi này giúp điều chỉnh cả cách giải thích và cách tổ chức giao diện.

### 5.2. Phân định trách nhiệm trong implementation

| Thành phần | Nhiệm vụ |
|---|---|
| `energyDetailAt()` / `energyOf()` | Tính E từ chênh lệch RGB lân cận, chuẩn bị đầu vào cho DP |
| `DpStepper` | Tính chi phí tối thiểu tới từng pixel, lưu parent, chọn điểm cuối và truy vết |
| `removeSeam()` | Xóa seam đã tìm khỏi dữ liệu pixel và cập nhật mask |
| `LearningSession` / `lessonWorker.ts` | Quản lý phiên, tiếp tục thuật toán theo lệnh và gửi dữ liệu quan sát |
| `App.tsx` | Điều phối xem seam, xóa seam và lặp đến kích thước đích |

DP sử dụng E làm đầu vào. Với seam dọc, trạng thái D tại pixel là tổng năng lượng nhỏ nhất của đường hợp lệ kết thúc ở pixel đó. Thuật toán chọn trong các tiền nhiệm hợp lệ của hàng trước, cộng E hiện tại và lưu quyết định vào parent. Sau hàng cuối, nó chọn điểm cuối có D hữu hạn nhỏ nhất và truy ngược parent.

Seam ngang được xử lý bằng chuyển vị. Khi trực quan, tọa độ được chuyển về ảnh gốc để người dùng đối chiếu đúng pixel. Các biến thô trong lõi được chú thích khi chúng dùng tọa độ chuyển vị.

### 5.3. Sửa workflow trực quan

Sinh viên phản hồi rằng UI chưa thể hiện việc DP chạy lại khi thu nhỏ ảnh liên tục. AI điều chỉnh chu trình hiển thị theo trạng thái thực:

**Chuẩn bị E → tính D/parent → chọn điểm cuối → truy vết → giữ seam để quan sát → xóa seam → khởi tạo trên ảnh mới.**

Mỗi lần xóa làm thay đổi ảnh và mask. Vì vậy, E và seam của lượt tiếp theo phải được tính lại trên dữ liệu mới. Thanh quy trình, bộ đếm và lịch sử xóa seam hỗ trợ người xem nhận biết các lượt tính riêng biệt.

Kiểm thử kiểm tra việc tính lại sau hai lần xóa ở cả hai hướng. Trong lượt kiểm tra trình duyệt cuối, ảnh 640 × 400 được thu nhỏ hai seam dọc thành 638 × 400; số lượt xóa đúng và phiên E/D được khởi tạo lại sau khi ảnh đổi.

## 6. Điều chỉnh bố cục và khắc phục hồi quy chức năng

### 6.1. Chuyển trọng tâm sang trực quan DP

Sinh viên yêu cầu dùng taste skill để sửa UI, sau đó nhấn mạnh chỉ muốn làm nổi bật trực quan DP. AI tổ chức lại workspace: ảnh và công cụ tương tác ở một phía; điều khiển chạy, mã nguồn, bảng D và quyết định ở phía còn lại. Các tác vụ ảnh nằm trong phần riêng. Trên màn hình nhỏ, phần DP xuất hiện sau ảnh và trước các tác vụ ảnh phụ.

Việc giảm cửa sổ pixel xuống 6 × 5 giúp đọc giá trị D và E dễ hơn. Khung mã được đưa ngay dưới điều khiển chạy để có thể theo dõi liên tục. Chú giải, trạng thái chữ và bảng quyết định bổ sung ý nghĩa cho màu đánh dấu.

### 6.2. Hồi quy được sinh viên phát hiện

Sau khi preview bố cục tập trung vào DP, sinh viên yêu cầu kiểm tra hồi quy chức năng. Yêu cầu được chuẩn hóa như sau:

> Rà lại toàn bộ chức năng đã được chấp nhận sau khi đổi bố cục. Khôi phục tác vụ bị thiếu hoặc khó tìm, đồng thời giữ vùng quan sát DP dễ theo dõi. Preview lại các workflow xem/xóa seam, thu nhỏ, điều khiển phiên, lịch sử, xuất PNG và so sánh.

Phản hồi cho thấy cách thu hẹp giao diện trước đó làm thiếu hoặc khó tìm các chức năng ảnh mà sinh viên vẫn cần. AI khôi phục các thao tác xem/xóa seam, thu nhỏ đến đích, điều khiển quá trình, reset, xuất PNG, so sánh và lịch sử, đồng thời giữ trực quan DP làm phần chính.

Việc này cho thấy kết quả AI cần được đánh giá theo cả mục tiêu mới và các yêu cầu đã được chấp nhận trước đó. Tập trung một nội dung trên UI cần đi cùng việc duy trì khả năng truy cập các chức năng đang sử dụng.

## 7. Sửa UX cọ vẽ và độ ổn định bố cục

### 7.1. Vấn đề được phản hồi

Sinh viên nhận thấy khi sử dụng cọ bảo vệ, UI cập nhật liên tục; khi DP chạy, section truy vết co giãn gây cảm giác lag. Phản hồi này cụ thể hóa yêu cầu UX thành hai vấn đề có thể kiểm tra: cập nhật giao diện trong lúc kéo cọ và thay đổi kích thước vùng thông tin khi chạy.

### 7.2. Giải pháp triển khai

AI tách lớp mask và lớp tiến độ khỏi canvas nền. Trong một nét cọ, dữ liệu mask tạm được giữ qua ref và vẽ trực tiếp trên lớp canvas; khi kết thúc nét mới commit mask về trạng thái ứng dụng và tạo phiên tính mới. Nội suy các điểm giữa hai vị trí chuột giúp nét kéo liên tục.

Khung mã và khung chi tiết DP có chiều cao cố định cùng vùng cuộn riêng. Các hàng trạng thái và điều khiển được giữ ổn định. Các chế độ chạy nhanh gộp nhiều bước thật trong mỗi nhịp để giảm tần suất cập nhật UI.

### 7.3. Bằng chứng kiểm tra

Trong lượt xác minh cuối, kéo cọ qua 40 sự kiện di chuyển không tạo mutation DOM ở section DP trong lúc kéo. Quan sát này xác nhận phần DOM được theo dõi không bị cập nhật liên tục bởi nét cọ; nó không phải phép đo toàn bộ số lần render React.

Chiều cao section DP, khung mã và khung chi tiết được lấy mẫu mỗi 20 ms suốt một lượt xem seam. Độ dao động đo được là 0 pixel ở viewport desktop 1440 pixel và mobile 390 pixel. Không phát hiện tràn ngang tại 1440, 1024 và 390 pixel trong các lượt đã kiểm tra.

Các phép đo trên được thực hiện bằng Chrome headless. Chúng chưa thay thế kiểm tra FPS hoặc tương tác cảm ứng trên thiết bị thật.

## 8. Từ hiển thị đoạn mã sang thực thi có điểm dừng

### 8.1. Yêu cầu quyết định

Sinh viên yêu cầu:

> Gắn dòng mã được đánh dấu với thao tác vừa thực thi trong lõi. Các bước đọc, so sánh, cập nhật biến, ghi D và ghi parent phải có checkpoint phân biệt; không hiện dữ liệu trước dòng ghi. Kiểm tra việc đổi chế độ và dừng trước pixel được chọn.

Hiển thị một đoạn mã theo tên giai đoạn chưa đáp ứng mức chi tiết này. Để quan sát đọc tiền nhiệm, so sánh và ghi dữ liệu, thuật toán cần có trạng thái trung gian tương ứng với từng thao tác.

### 8.2. Thay đổi lõi và cơ chế đồng bộ

AI tổ chức thao tác của `DpStepper` trong generator `executeStep()`. Hàm `stepInstruction()` tiếp tục generator đến checkpoint sau thao tác thực tế; `step()` tiêu thụ cùng generator theo sự kiện hoàn tất. Hai chế độ dùng cùng D, parent và tiến trình đang dở.

Sự kiện `InstructionEvent` gồm dòng nguồn, biến hiện tại, sự kiện pixel, trạng thái hoàn tất và loại ghi nếu có. `LearningSession` chuyển sự kiện thành dữ liệu hiển thị. `sourceTrace.ts` đọc trực tiếp `core.ts` dưới dạng văn bản, tìm dòng tương ứng với checkpoint, giữ số dòng và ẩn các dòng gửi sự kiện khỏi khung đọc mã. Khung mã tự cuộn đến dòng vừa thực hiện.

`DecisionStep.tsx` trình bày tiền nhiệm chưa đọc, đang xét, đã đọc; best và chosen tạm thời; D đã ghi; parent đã lưu. Snapshot đọc dữ liệu và nhánh so sánh của lõi, không chạy thêm phép tìm min riêng để tạo quyết định trên UI.

### 8.3. Các sai lệch được phát hiện và sửa khi hoàn thiện

1. **Biến xuất hiện quá sớm:** checkpoint đầu được chuyển về trước khai báo best/chosen, để UI chưa hiển thị các biến đó như đã tồn tại.
2. **Gộp thời điểm ghi D và parent:** bổ sung cờ riêng; D hiện sau thao tác ghi D, parent hiện sau thao tác ghi parent.
3. **Nhầm Infinity với dữ liệu đã tính:** tách cờ đã ghi khỏi giá trị khởi tạo; UI phân biệt chưa ghi, bị mask chặn và không có đường khả thi.
4. **Nút quan sát chạy qua pixel đích:** sửa điều kiện dừng để tính các pixel trước điểm chọn rồi dừng trước chính pixel đó.
5. **Lặp pixel truy vết khi chuyển chế độ:** bổ sung `tracePublished` để một pixel đã gửi ở chế độ từng dòng không được gửi lại khi hoàn tất bước bằng chế độ nhanh.
6. **Tác vụ toàn ảnh quá chậm ở từng dòng:** các lệnh xem/xóa seam và thu nhỏ tự chọn 4096 pixel/nhịp; người dùng vẫn có thể chuyển về từng dòng.
7. **Energy chỉ quan sát được sau kết quả seam:** giữ E đã chuẩn bị trong trạng thái hiển thị, cho phép xem bản đồ năng lượng ngay trước khi chạy DP.

Các kiểm thử mới kiểm tra thứ tự ghi, nhánh so sánh, tọa độ ngang, snapshot, chuyển chế độ giữa một pixel và truy vết không lặp. Trong kiểm tra PNG 3 × 3, dòng ghi D tại (0,0) cho D = 120,4 trong khi parent còn “Chưa ghi”; bước tiếp theo mới hiện parent = −1. Tại (1,1), D = 361,2 và parent = (0,0) được hiển thị ở đúng thao tác tương ứng. Các số trên là giá trị làm tròn để đọc trên UI.

Khung mã phản ánh các thao tác DP được gắn checkpoint. Nó không phải debugger cho mọi câu lệnh JavaScript; các thao tác chuẩn bị E và xóa seam không có cùng mức điểm dừng chi tiết như lõi DP. Ở chế độ nhanh, UI hiển thị bước cuối của nhịp. Khi muốn quan sát từng thao tác, người dùng chọn chế độ từng dòng.

## 9. Quy trình kiểm chứng kết quả AI

### 9.1. Phản hồi của sinh viên

Sinh viên kiểm tra định hướng và hành vi nhìn thấy trên sản phẩm: lưới có dùng ảnh thật hay không, vai trò DP có được làm rõ hay không, workflow nhiều seam có liên tục hay không, chức năng có bị mất hay không và UI có thuận tiện hay không. Các phản hồi trở thành yêu cầu sửa và tiêu chí xác nhận cho lượt tiếp theo.

Lịch sử không đủ để khẳng định sinh viên tự đọc hoặc tự sửa mọi dòng mã. Đóng góp được ghi nhận trực tiếp là xác định và điều chỉnh yêu cầu, chất vấn các điểm chưa rõ, phát hiện vấn đề sử dụng và yêu cầu kiểm chứng.

### 9.2. Kiểm chứng kỹ thuật do trợ lý thực hiện

| Nhóm kiểm tra | Nội dung | Giá trị của bằng chứng |
|---|---|---|
| Đối chiếu độc lập | DP so với vét cạn trên 40 lưới 4 × 4 có năng lượng và mask xác định | Kiểm tra chi phí tối ưu bằng cách giải khác với DP |
| Bất biến seam | Độ dài, miền tọa độ, bước lệch và tránh mask | Kiểm tra đường trả về hợp lệ |
| Biên và phá hòa | Một hàng/cột, năng lượng đồng đều, mask chặn hoàn toàn hoặc giữa chừng | Kiểm tra trường hợp đặc biệt và kết quả xác định |
| Xóa seam | Pixel, kích thước và mask qua nhiều lượt, cả hai hướng | Kiểm tra tác động lên ảnh và đầu vào lượt sau |
| Phiên và thực thi | E chuẩn bị trước DP, D chưa chạy ở trạng thái sẵn sàng; D/parent ghi riêng; nhanh và từng dòng cùng kết quả | Kiểm tra đồng bộ thuật toán–trực quan |
| Mã và quyết định | Dòng nguồn khớp checkpoint, trạng thái đọc/chọn/ghi đúng thời điểm | Kiểm tra tính trung thực của UI |
| Tọa độ | Canvas zoom/cuộn và chuyển vị ngang | Kiểm tra pixel được quan sát và bảo vệ |
| Trình duyệt | Upload, chạy, tạm dừng, mask, thu nhỏ và responsive | Kiểm tra workflow thực tế |

Các kiểm thử đối chiếu phiên với `findSeam()` xác nhận tính nhất quán với lõi dùng chung; chúng không phải một lời giải độc lập. Vai trò đối chiếu độc lập thuộc phép vét cạn trong `core.test.ts`.

### 9.3. Kết quả ở mốc hiện trạng

Lượt kiểm lỗi trước khi soạn bản tường thuật ghi nhận:

- `npm.cmd run typecheck`: thành công.
- `npm.cmd test`: **37/37 ca**, thuộc 6 file kiểm thử.
- `npm.cmd run build`: thành công.
- Ảnh mẫu 640 × 400: tính đủ 256.000 trạng thái D, truy vết seam dọc 400 pixel; tổng năng lượng hiển thị 2039,6; thao tác xem seam giữ nguyên kích thước.
- Thu nhỏ hai seam dọc: ảnh đạt 638 × 400, workflow ghi hoàn tất 2/2 seam.
- DP ngang tại pixel quan sát (1,2) hiển thị tiền nhiệm (0,1), (0,2) trong tọa độ ảnh gốc.
- Tạm dừng giữ dòng mã sáng; tiếp tục chạy trên trạng thái hiện tại.
- Mask phủ kín ảnh 3 × 3 kết thúc với thông báo không có seam hợp lệ.
- Không ghi nhận lỗi JavaScript trong các workflow được kiểm tra ở lượt cuối.

37 ca kiểm thử là số ca của runner, không phải số ảnh của một bộ dữ liệu thực nghiệm. Một ca có thể kiểm tra nhiều đầu vào, như 40 lưới của phép đối chiếu vét cạn.

Trong quá trình tự động hóa trình duyệt, một số lượt kiểm tra gặp lỗi ở script QA: kiểm tra giá trị JavaScript `undefined` quá sớm, selector bị sai dấu nháy hoặc giả định hướng seam không khớp hướng đang chọn. Trợ lý sửa script rồi chạy lại trước khi ghi kết quả thành công. Các lỗi của công cụ kiểm tra được tách khỏi lỗi của sản phẩm để tránh diễn giải sai kết quả.

## 10. Đánh giá việc sử dụng AI và phần còn cần hoàn thiện

AI hỗ trợ triển khai nhanh nhiều thành phần có liên hệ: lõi DP, Worker, Canvas, giao diện, kiểm thử và tài liệu. Tuy nhiên, kết quả đầu tiên vẫn cần được điều chỉnh qua sử dụng thực tế. Những vấn đề ảnh hưởng trực tiếp tới mục tiêu đồ án — dữ liệu lưới độc lập, workflow chưa rõ, chức năng bị thiếu, cập nhật UI trong khi vẽ và mã chưa theo thao tác — được sinh viên nêu ra qua nhiều lượt phản hồi.

Quá trình phát triển cho thấy prompt chi tiết giúp thiết lập phạm vi nhưng chưa bảo đảm diễn giải đúng mọi ưu tiên. Tiêu chí như “trực quan DP” cần được chuyển thành hành vi kiểm tra được: dùng cùng ảnh/mask, tiếp tục cùng trạng thái, chưa hiện dữ liệu trước khi ghi, hiển thị parent đúng tọa độ và tính lại sau mỗi lần xóa seam. Kiểm thử được bổ sung theo các sai lệch cụ thể này.

Ở mốc hiện tại, demo đã thể hiện các thao tác DP trên dữ liệu thật và có bằng chứng kiểm lỗi. Những phần chưa được xác minh hoặc hoàn tất cần ghi rõ:

- Chưa đo thời gian thuật toán theo nhiều kích thước và loại ảnh; chưa có benchmark FPS.
- Chưa kiểm tra cảm ứng trên thiết bị thật.
- Ảnh làm việc bị giới hạn cạnh dài 640 pixel; kết quả quan sát thuộc ảnh làm việc.
- Chạy nhanh chỉ hiển thị bước cuối của mỗi nhịp; checkpoint từng thao tác hiện tập trung ở DP.
- Các script QA trình duyệt tạm đã được dọn sau sử dụng; kiểm thử Vitest và mô tả workflow vẫn nằm trong dự án. Tự động hóa trình duyệt chưa được đóng gói thành bộ kiểm thử tái chạy trong source nộp.
- Bộ testcase nộp, video và toàn bộ report nguồn/PDF còn cần hoàn thiện theo yêu cầu học phần.
- Định danh mô hình của các phiên trước cần được đối chiếu từ lịch sử công cụ nếu bổ sung thông tin này vào bản nộp cuối.

Seam tối ưu được chứng minh và kiểm thử trên ảnh hiện tại. Chuỗi xóa nhiều seam không được khẳng định tối ưu toàn cục về chất lượng ảnh. Mask phản ánh vùng người dùng yêu cầu giữ; gradient RGB không tự xác định ý nghĩa ngữ nghĩa của vật thể.

## 11. Kết luận

Quá trình sử dụng AI trong dự án diễn ra qua chuỗi yêu cầu, triển khai, phản hồi và kiểm chứng. Sinh viên chuyển mục tiêu từ một demo xử lý ảnh có chế độ học sang quan sát trực tiếp DP trên ảnh thật, đồng thời yêu cầu duy trì các thao tác ảnh và cải thiện UX. Trợ lý AI triển khai các điều chỉnh trong mã nguồn và bổ sung kiểm tra để xác nhận.

Kết quả hiện tại thể hiện rõ liên hệ giữa pixel ảnh, E đầu vào, quyết định tiền nhiệm, D, parent, dòng mã, seam và lần xóa tiếp theo. Bản tường thuật ghi nhận cả những kết quả đạt được và các sai lệch phải sửa, qua đó cung cấp bằng chứng cụ thể về quá trình sử dụng AI, thay vì chỉ liệt kê công cụ đã dùng.

## 12. Danh mục bằng chứng trong dự án

| Tài liệu/mã nguồn | Nội dung có thể đối chiếu |
|---|---|
| [ai_prompt_log.md](ai_prompt_log.md) | Prompt đã chuẩn hóa và liên hệ với yêu cầu, kết quả theo giai đoạn |
| [README.md](../../README.md) | Công nghệ, cách chạy, chức năng và quy tắc sử dụng |
| [algorithm.md](../reference/algorithm.md) | Mô hình, công thức, tính đúng đắn, độ phức tạp và giới hạn |
| [verification.md](../testing/verification.md) | Kết quả kiểm lỗi ở mốc hiện trạng |
| [demo.md](../reference/demo.md) | Kịch bản trình diễn và chu trình thao tác ảnh |
| [core.ts](../../src/core.ts) | Năng lượng, DP có điểm dừng, chuyển vị và xóa seam |
| [learningSession.ts](../../src/learningSession.ts), [lessonWorker.ts](../../src/lessonWorker.ts) | Phiên tính, snapshot và thông điệp Worker |
| [ImageLearningLab.tsx](../../src/ImageLearningLab.tsx), [DecisionStep.tsx](../../src/DecisionStep.tsx), [sourceTrace.ts](../../src/sourceTrace.ts) | Bảng D, quyết định và dòng mã thực thi |
| [App.tsx](../../src/App.tsx), [geometry.ts](../../src/geometry.ts), [product.css](../../src/product.css) | Chu trình ảnh, cọ, zoom, tọa độ và bố cục |
| `src/core.test.ts`, `src/learningSession.test.ts`, `src/execution.test.ts`, `src/decision.test.ts`, `src/sourceTrace.test.ts`, `src/geometry.test.ts` | Các kiểm thử được dùng để kiểm chứng |

### Bảng đối chiếu prompt — kết quả — kiểm chứng

Mã P00–P15 tham chiếu nhóm yêu cầu trong phụ lục; prompt được biên tập để trình bày rõ tiêu chí, không được coi là nguyên văn đã gửi hoặc một lượt chạy mới.

| Prompt | Kết quả và điều chỉnh tiếp theo | Bằng chứng kiểm chứng |
|---|---|---|
| P00 | Xây dựng ứng dụng, lõi Seam Carving, chức năng ảnh và tài liệu; lưới độc lập tiếp tục được sửa ở giai đoạn sau | Source, `core.test.ts`, README và tài liệu thuật toán |
| P01–P03 | Chuyển quan sát sang ảnh/mask hiện tại, bổ sung zoom và ánh xạ tọa độ | `learningSession.test.ts`, `geometry.test.ts`, kiểm tra pixel/mask trên trình duyệt |
| P04–P07 | Làm rõ nhiệm vụ DP, tọa độ ngang và chu trình chạy lại sau xóa seam | Kiểm thử hai lần xóa ở hai hướng; workflow 640 × 400 → 638 × 400 |
| P08–P09 | Tổ chức lại bố cục và làm nổi bật phần quan sát DP | Source UI; kiểm tra responsive ở 1440, 1024 và 390 pixel |
| P10 | Khôi phục các chức năng ảnh sau phản hồi hồi quy | UI hiện tại và kết quả kiểm tra các tác vụ ảnh đã ghi nhận |
| P11 | Tách mask tạm trong nét cọ, giữ chiều cao khung thông tin | 40 sự kiện kéo không mutation DOM phần DP; đo dao động chiều cao 0 pixel |
| P12 | Generator và checkpoint gắn với thao tác; dòng mã tự theo bước | `execution.test.ts`, `sourceTrace.test.ts`; thử chạy/tạm dừng từng dòng |
| P13 | Hoàn thiện snapshot quyết định, sửa seek, đổi chế độ và truy vết | `decision.test.ts`; kiểm tra ghi D trước parent và pixel đích trên PNG 3 × 3 |
| P14 | Đối chiếu yêu cầu học phần, xác định phần bộ nộp còn thiếu | Kiểm tra chỉ đọc source và tài liệu; kết quả được phản ánh ở mục 10 |
| P15 | Soạn chương tường thuật và phụ lục prompt | Đối chiếu source, dữ liệu kiểm lỗi và nguyên văn prompt ban đầu; kiểm tra liên kết nội bộ |

**Công bố sử dụng AI khi soạn báo cáo:** Bản tường thuật này cũng được trợ lý Codex hỗ trợ soạn từ hồ sơ trao đổi và mã nguồn hiện có theo yêu cầu của sinh viên. Việc rà soát và bổ sung thông tin cá nhân, lý do chọn đề tài, định danh mô hình từng phiên hoặc thao tác sinh viên thực hiện ngoài lịch sử được cung cấp cần do sinh viên xác nhận trước khi đưa vào report nộp.
