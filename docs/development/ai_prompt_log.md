# Phụ lục: Các prompt được chuẩn hóa theo mục tiêu phát triển

**Đây là bản chuẩn hóa từ yêu cầu gốc, không phải nguyên văn đã gửi cho AI.** Các prompt dưới đây được biên tập để trình bày rõ vai trò, bối cảnh, nhiệm vụ, ràng buộc và tiêu chí kiểm chứng. Chúng giữ mục đích của các yêu cầu P00–P25, nhưng không được coi là bằng chứng rằng câu chữ chuẩn hóa đã được gửi hoặc chạy lại. Kết quả ghi sau mỗi nhóm được đối chiếu từ hồ sơ phát triển, source và QA đã lưu; không phải kết quả mới sinh bởi prompt trong phụ lục.

Mã P phục vụ truy vết nội dung, không phải mã phiên, ngày gửi hoặc phiên bản commit. Sinh viên xác nhận đã sử dụng GPT 6.1 Sol và GPT 6 Astra trong Codex; không gán model nào cho từng giai đoạn khi chưa có metadata. Sinh viên cũng xác nhận mở preview và thử các luồng liên quan sau khi AI triển khai. Hoạt động preview này được phân biệt với QA tự động do trợ lý hỗ trợ xây dựng và thực hiện.

## P00 — Xây dựng phiên bản nền tảng

**Prompt chuẩn hóa**

```text
Vai trò: Kỹ sư phần mềm phụ trách demo thuật toán CS112.
Bối cảnh: Xây dựng Seam Carving để nối ảnh đầu vào, quyết định DP và kết quả trực quan.
Nhiệm vụ: Triển khai ứng dụng local bằng React, TypeScript, Vite và Canvas; tách lõi tính E, tìm seam, xóa seam/mask và xử lý hai hướng. Cung cấp PNG/JPEG, ảnh mẫu, mask cứng, xem/xóa seam, giảm đến đích, điều khiển, xuất PNG và so sánh scale/crop. Chế độ học ban đầu dùng lưới nhỏ cho phép sửa E không âm và đánh dấu bảo vệ, dùng cùng lõi thuật toán.
Ràng buộc: Xử lý trong trình duyệt; không API AI, backend hay tính năng ngoài phạm vi. Nêu gradient RGB, biên và phá hòa. Không coi chuỗi xóa là tối ưu toàn cục. Giới hạn ảnh làm việc phải được thông báo rõ.
Kiểm chứng: Đối chiếu DP với vét cạn trên dữ liệu nhỏ; kiểm tra seam, mask, biên, xóa lặp và input sai; chạy các gate phù hợp. Bàn giao source, hướng dẫn, giải thích thuật toán và kết quả kiểm tra thực tế, ghi rõ phần chưa xác minh.
```

**Kết quả có bằng chứng:** Lõi TypeScript, ứng dụng và tài liệu được tạo. Lưới học độc lập là kết quả đầu; P01–P03 điều chỉnh yêu cầu này thành quan sát ảnh hiện tại. Bản cuối không duy trì chức năng sửa E của lưới riêng. Căn cứ: `development_ai_report.md` mục 3, source, các kiểm thử lõi và `algorithm.md`.

## P01–P03 — Đồng bộ nguồn dữ liệu và tọa độ

**Ánh xạ:** P01 kiểm tra lưới học có dùng ảnh upload; P02 yêu cầu đồng bộ ảnh/mask/pixel và zoom; P03 phản hồi vùng quan sát vẫn chưa khớp.

**Prompt chuẩn hóa**

```text
Vai trò: Kỹ sư trực quan hóa dữ liệu và tương tác Canvas.
Bối cảnh: Lưới học riêng chưa chứng minh DP đang xử lý chính ảnh được mở; zoom và bố cục có thể gây sai tọa độ.
Nhiệm vụ: Cho ảnh, mask, RGB, E, D, parent và seam dùng cùng Raster hiện tại. Thay lưới độc lập bằng cửa sổ quan sát dữ liệu ảnh; bổ sung zoom và rà ánh xạ pointer về pixel.
Ràng buộc: Cửa sổ nhỏ không giới hạn miền chạy DP. Zoom không thay dữ liệu ảnh. Seam ngang phải hiển thị tọa độ vật lý; thay input phải vô hiệu hóa phiên cũ.
Kiểm chứng: Đối chiếu RGB với fixture, E sẵn sàng/D chưa chạy, tọa độ khi zoom/cuộn, cọ một pixel, tẩy và clear mask. Cung cấp luồng preview để sinh viên đối chiếu vị trí trên ảnh với bảng.
```

**Kết quả có bằng chứng:** ImageLearningLab quan sát toàn ảnh qua cửa sổ 6 × 5; geometry chuyển tọa độ canvas về pixel. Căn cứ: geometry tests; UI-07, UI-14, UI-16…UI-18; `development_ai_report.md` mục 4.

## P04–P06 — Xác định trách nhiệm DP và liên hệ với UI

**Ánh xạ:** P04 đặt trực quan DP làm trọng tâm; P05 làm rõ thời điểm/phạm vi E, DP và xóa; P06 yêu cầu thấy thuật toán hoạt động trên ảnh cụ thể.

**Prompt chuẩn hóa**

```text
Vai trò: Chuyên gia thuật toán và thiết kế thông tin.
Bối cảnh: Người xem cần hiểu DP xử lý gì, thay vì chỉ thấy ảnh sau thu nhỏ.
Nhiệm vụ: Phân biệt chuẩn bị E từ RGB, tính D/parent bằng DP và xóa seam. Trực quan các tiền nhiệm, chi phí, lựa chọn tạm, kết quả ghi và đường trên chính ảnh làm việc.
Ràng buộc: D là tổng chi phí tới pixel, không phải E riêng. Dữ liệu UI phải đọc từ thực thi lõi; không tạo mô phỏng quyết định riêng hoặc hiển thị kết quả trước thao tác.
Kiểm chứng: Giải thích trạng thái, truy hồi, biên, thứ tự hàng và truy vết bằng một input xác định; đối chiếu dữ liệu hiển thị với trạng thái lõi và cho phép preview quyết định tại một pixel.
```

**Kết quả có bằng chứng:** Trách nhiệm energyDetailAt/DpStepper/removeSeam được phân định; bảng và quyết định gắn với dữ liệu phiên. Căn cứ: `algorithm.md`, `report.md` chương 3–4, UI-09/UI-11/UI-21.

## P07 — Thể hiện việc chạy lại sau mỗi lần xóa seam

**Prompt chuẩn hóa**

```text
Vai trò: Kỹ sư điều phối workflow thuật toán.
Bối cảnh: Thu nhỏ nhiều pixel phải gồm nhiều lượt giải trên ảnh đổi kích thước; UI hiện chưa thể hiện rõ các lượt.
Nhiệm vụ: Nối E → D/parent → điểm cuối → truy vết → giữ seam → xóa → phiên mới; cập nhật tiến độ, kích thước và lịch sử theo từng lượt.
Ràng buộc: Dùng đúng seam Worker trả về; cập nhật pixel và mask cùng nhau; không tái sử dụng kết quả ảnh cũ. Pause, cancel, reset và reply lỗi thời phải giữ đúng trạng thái.
Kiểm chứng: Preview ít nhất chu trình xóa lặp và đối chiếu các lượt ở cả hai hướng với cost/seam, kích thước và byte ảnh/mask kỳ vọng.
```

**Kết quả có bằng chứng:** UI-22…UI-24 kiểm tra xóa lặp; IMG-05 có ba lượt 4 × 5 → 1 × 5 với seam/cost khác nhau. Căn cứ: `report.md` mục 4.6, oracle và `demo-validation.json`.

## P08–P10 — Bố cục ưu tiên DP và bảo toàn chức năng

**Ánh xạ:** P08 cải thiện UI bằng taste skill; P09 đưa DP và mã thực thi thành trọng tâm; P10 phản hồi mất/khó truy cập chức năng trước đó.

**Prompt chuẩn hóa**

```text
Vai trò: Kỹ sư UX và frontend.
Bối cảnh: DP cần nổi bật nhưng thao tác ảnh đã có phải tiếp tục sử dụng được.
Nhiệm vụ: Tổ chức ảnh/công cụ, điều khiển chạy, mã, bảng và quyết định thành bố cục dễ theo dõi. Rà và khôi phục các tác vụ ảnh bị thiếu hoặc khó tìm sau tái bố trí.
Ràng buộc: Giữ nhập ảnh, bảo vệ, xem/xóa seam, đích, pause/cancel/reset, lịch sử, PNG và so sánh. Trạng thái chữ phải bổ sung nghĩa cho màu; bố cục thích nghi màn hình nhỏ.
Kiểm chứng: Preview các luồng đã chấp nhận trước khi chỉnh UI; kiểm tra tác vụ ảnh, responsive và khả năng truy cập vùng DP. Không coi ưu tiên thị giác là lý do loại bỏ chức năng.
```

**Kết quả có bằng chứng:** Các tác vụ ảnh được giữ trong khu riêng; vùng DP được ưu tiên. Căn cứ: `development_ai_report.md` mục 6; UI-21…UI-31.

## P11 — Giảm cập nhật trong nét cọ và ổn định khung

**Prompt chuẩn hóa**

```text
Vai trò: Kỹ sư frontend phụ trách hiệu năng tương tác.
Bối cảnh: Kéo cọ làm vùng DP cập nhật liên tục; khung truy vết thay chiều cao khi chạy.
Nhiệm vụ: Tách mask tạm trong nét khỏi commit state; ổn định chiều cao khung mã/quyết định và giữ nội dung cuộn được.
Ràng buộc: Mask phải chính xác, nội suy nét không đứt, commit cuối nét làm mất hiệu lực phiên cũ. Không thay thao tác thật bằng animation giả.
Kiểm chứng: Preview kéo/tẩy và chạy DP; đo DOM mutation, số phiên sau nét và dao động chiều cao theo kịch bản. Phân biệt những phép đo này với React render count, FPS và cảm ứng thật.
```

**Kết quả có bằng chứng:** Ref/canvas overlay và commit cuối nét; UI-19 ghi 40 move, một Worker sau commit; UI-32 ghi dao động 0 pixel trong workflow đã đo. Không có phép đo FPS. Căn cứ: `evaluation.md` mục 5, `ui.json`.

## P12–P13 — Checkpoint thực thi và hoàn thiện quyết định

**Ánh xạ:** P12 yêu cầu mã theo thao tác đang chạy; P13 cho phép triển khai sửa còn lại và kiểm lỗi theo mục tiêu.

**Prompt chuẩn hóa**

```text
Vai trò: Kỹ sư instrumentation và kiểm chứng thuật toán.
Bối cảnh: Tô đoạn mã theo giai đoạn chưa thể hiện thời điểm đọc, so sánh và ghi dữ liệu.
Nhiệm vụ: Gắn checkpoint sau thao tác DP thực; khung mã trích source, snapshot lấy state/locals lõi. Chế độ từng dòng và nhanh phải tiếp tục cùng tiến trình. Rà các sai lệch về biến xuất hiện sớm, D/parent, Infinity, seek và truy vết khi đổi chế độ.
Ràng buộc: Không tính trước rồi phát lại trace; không tìm min riêng trên UI; D ghi trước parent. Seek dừng trước pixel đích; ngang hiển thị tọa độ ảnh.
Kiểm chứng: Preview từng bước một quyết định; kiểm tra checkpoint, ghi dữ liệu, chuyển chế độ và truy vết không lặp bằng test và UI. Nêu giới hạn instrumentation và hiển thị cuối nhịp ở chế độ nhanh.
```

**Kết quả có bằng chứng:** Generator, cờ ghi và tracePublished; IMG-05 tại (2,2) ghi D = 697.3 trước parent (3,1). Căn cứ: execution/decision/sourceTrace tests; UI-09…UI-14; `demo-validation.json`.

## P14–P15 — Đối chiếu đề và tường thuật phát triển

**Ánh xạ:** P14 yêu cầu kiểm tra tiến độ ở lượt chỉ đọc; P15 yêu cầu soạn tường thuật sử dụng AI. Hai nhiệm vụ có phạm vi khác nhau, không được gộp thành quyền sửa trong lượt kiểm tra.

**Prompt chuẩn hóa**

```text
Vai trò: Người đánh giá yêu cầu và technical writer.
Bối cảnh: Cần đối chiếu bài tập lớn và trình bày quá trình xây dựng demo có bằng chứng.
Nhiệm vụ: Ở lượt đánh giá chỉ đọc, lập đối chiếu yêu cầu/sản phẩm và khoảng trống. Khi được giao soạn tài liệu, tường thuật yêu cầu → thiết kế → kết quả đầu → phản hồi → sửa → kiểm chứng.
Ràng buộc: Giữ giới hạn không sửa của lượt audit. Phân biệt sinh viên đặt yêu cầu/preview với AI viết mã/chạy QA. Không tạo model, thời điểm, commit, công sức hoặc hoạt động độc lập chưa xác nhận.
Kiểm chứng: Mỗi giai đoạn dẫn prompt, source/tài liệu và kết quả có thật; ghi rõ phần chưa hoàn tất thay vì chỉ liệt kê tên công cụ.
```

**Kết quả có bằng chứng:** `development_ai_report.md` và chương tường thuật được tạo; các trạng thái thiếu ở bản lịch sử được phân biệt với mốc QA sau đó. Căn cứ: `report.md` chương 6, `verification.md`.

## P16–P19 — Lời thuyết minh có trọng tâm DP

**Ánh xạ:** P16 xác định file Markdown; P17 yêu cầu chỉ lời nói; P18 yêu cầu thuyết trình thuật toán; P19 kiểm tra vai trò DP và quy trình.

**Prompt chuẩn hóa**

```text
Vai trò: Biên kịch kỹ thuật viết lời nói tiếng Việt cho TTS.
Bối cảnh: Giảng viên cần theo dõi DP trên UI; bản giới thiệu hoặc hướng dẫn chuẩn bị chưa đáp ứng.
Nhiệm vụ: Viết lời thoại xưng Em, giải thích E, trạng thái D, truy hồi/biên, ví dụ số khớp demo, truy vết, xóa và tính lại; nêu vì sao là DP.
Ràng buộc: Chỉ dùng chức năng/số liệu trong docs; không câu chỉ dẫn sân khấu, checklist hoặc báo cáo trong file đọc giọng. Thuật ngữ và số phải dễ phát âm; không coi đường tới pixel là seam toàn ảnh.
Kiểm chứng: Đối chiếu phép tính với ví dụ xác định, đọc thử mạch lời và kiểm tra người nghe nhận ra DP xử lý gì ở từng bước.
```

**Kết quả có bằng chứng:** Lời nói dùng IMG-05 và quyết định tại (2,2), tách E/DP/xóa. Căn cứ: file thuyết minh, chương 4 và MP4 hiện có; chưa có khảo sát người học MAN-03.

## P20 — Đồng bộ âm thanh có sẵn với video UI

**Prompt chuẩn hóa**

```text
Vai trò: Người dựng video demo thuật toán.
Bối cảnh: Sinh viên đã cung cấp WAV thuyết minh.
Nhiệm vụ: Ghi thao tác UI thực phù hợp từng ý lời nói, dựng MP4 đồng bộ âm thanh và diễn biến dữ liệu.
Ràng buộc: Không thay dữ liệu thuật toán để khớp lời; không thêm chức năng giả. Giữ trạng thái và số liệu của ví dụ, phân biệt phạm vi clip với toàn bộ yêu cầu video.
Kiểm chứng: Kiểm tra âm thanh nguồn, các checkpoint và kích thước/trạng thái UI; báo rõ đoạn nào chưa giới thiệu chức năng.
```

**Kết quả có bằng chứng:** seam_carving_demo.mp4 dài 198,67 giây; tập trung DP, chưa bao quát đầy đủ chức năng. Căn cứ: hồ sơ video của giai đoạn trước, được giữ trong kho lịch sử project_archive/2026-10-12_organization/production_history/video. Không coi thời lượng dưới năm phút là vi phạm REQUIRES.md.

## P21–P23 — Đánh giá và bản báo cáo chỉnh sửa được

**Ánh xạ:** P21 hỏi mức hoàn thành sau video; P22 yêu cầu Word kèm bìa; P23 yêu cầu đọc REQUIRES.md và đánh giá ở lượt không sửa.

**Prompt chuẩn hóa**

```text
Vai trò: Reviewer yêu cầu và biên tập tài liệu.
Bối cảnh: Source, tài liệu và video đã có nhưng bộ nộp cần được đối chiếu với đề giảng viên.
Nhiệm vụ: Đánh giá yêu cầu bằng chứng, ưu tiên cải thiện và nêu cách làm; ở lượt riêng được phép chuyển đổi, cung cấp DOCX chỉnh sửa được kèm bìa.
Ràng buộc: Lượt audit không sửa source/file; không coi phần trăm ước lượng là điểm chính thức. Thông tin cá nhân dùng dữ liệu sinh viên cung cấp. Word/PDF phải được kiểm tra nhất quán.
Kiểm chứng: Rà đủ sản phẩm, nội dung report và phạm vi video; xác nhận nguồn Word và bản xuất thay vì chỉ kiểm tra file tồn tại.
```

**Kết quả có bằng chứng:** Có bản DOCX chỉnh sửa được; audit phát hiện Word/PDF chưa thống nhất và video thiếu phạm vi chức năng. Căn cứ: `REQUIRES.md`, tài liệu report và lịch sử đối chiếu. Tỷ lệ ước lượng không phải thang điểm giảng viên.

## P24–P25 — Hoàn thiện theo trọng tâm xây dựng demo

**Ánh xạ:** P24 xác định tường thuật xây dựng là nội dung quan trọng nhất; P25 yêu cầu bổ sung cả báo cáo và lời nói, chọn bản đầy đủ 10–12 phút.

**Prompt chuẩn hóa**

```text
Vai trò: Technical reporter và biên kịch thuyết trình thuật toán.
Bối cảnh: Cần đáp ứng REQUIRES.md, ưu tiên quá trình xây dựng thay vì chỉ liệt kê sản phẩm.
Nhiệm vụ: Mở rộng báo cáo bằng các trường hợp ảnh thật, checkpoint và chạy lại sau xóa; nối yêu cầu, thiết kế, phản hồi preview, sửa và bằng chứng QA. Viết lời nói thuần văn bản khoảng 10–12 phút bao quát thuật toán, chức năng, quá trình xây dựng và đánh giá.
Ràng buộc: Không tạo trải nghiệm cá nhân hoặc kết quả chưa có. Phân biệt model đã được xác nhận với phân công chưa biết; preview sinh viên với QA tự động. Lượt sửa lời không tự cập nhật WAV/MP4.
Kiểm chứng: Đối chiếu toàn bộ yêu cầu, ví dụ số, thông tin phiên bản, phạm vi kiểm thử và khả năng đọc giọng; rà Word/PDF sau xuất.
```

**Kết quả có bằng chứng:** Báo cáo đã mở rộng quá trình phát triển, đồng bộ bản nguồn/PDF và có lời nói đầy đủ phục vụ chuyển WAV. Âm thanh/video cũ chưa được tái tạo theo lời mới. Căn cứ: `report.md`, report nguồn/PDF và bản thuyết minh hiện có.

## Các yêu cầu QA/report bổ sung không gán mã P mới

Các yêu cầu chuẩn hóa QA và hoàn thiện report được lưu trong hồ sơ nhưng không có mã P riêng. Khi trình bày chúng, dùng mục tiêu: xây bộ dữ liệu tái lập, oracle độc lập cho ca nhỏ, kiểm tra toàn bộ trạng thái/pixel và lưu bằng chứng lỗi trước/sau; xuất nguồn và PDF với ví dụ khớp demo. Kết quả thực tế là 26 dataset, 37/37 Vitest, 97/97 runner, 33/33 UI tại mốc 06/10/2026. Không coi đây là kết quả chạy mới trong lượt biên tập prompt. MAN-01…MAN-04 vẫn chưa thực hiện.

## Quy tắc sử dụng phụ lục

Phụ lục chuẩn hóa giúp người đọc nhận ra ý định, phạm vi và tiêu chí của từng yêu cầu. Lịch sử phát triển được xác định từ hồ sơ gốc và kết quả đã lưu; các prompt biên tập không thay thế lịch sử ấy. Khi tái sử dụng prompt cho một lượt triển khai mới, phải kiểm tra phiên bản source, input và quyền thực hiện hiện tại; không gán sẵn số PASS của dự án này cho kết quả mới.