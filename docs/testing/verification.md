# Xác minh bản có bộ QA chuẩn hóa

## Dựng lại video theo Markdown — 15/10/2026

Video hiện hành dài **705,98 giây (11 phút 46 giây)**, 21.176 frame, lời đọc đúng thứ tự **55 đoạn** của `media/thuyet_minh_day_du.md`. Hash MD trước/sau không đổi. Tất cả giọng đọc được tạo lại trên CPU cục bộ bằng cùng giọng Hải Đăng; tổng hợp và ASR offline, chặn kết nối socket. Mười bảng giải thích DP dùng ảnh chụp UI thật và ghi rõ tính chất minh họa; footage thao tác Cọ/Tẩy/Xóa mask đã quay trước đó được giữ lại, căn theo lời đọc mới.

Giải mã toàn bộ hình và âm thanh đạt; đối chiếu waveform cả 55 đoạn đạt, tương quan thấp nhất 0,935, lệch tối đa 0,123 giây. ASR cục bộ đối chiếu 27 đoạn, có thể nhận sai thuật ngữ; chưa nghe duyệt thủ công. Đã rà trực quan 10 bảng DP và các checkpoint MP4: mở đầu, nạp ảnh, ghi D/parent, cọ hai pixel, tẩy còn một pixel, xóa mask, giữ pixel và chặn mọi seam. Đây là rà checkpoint, chưa xem liên tục toàn bộ video.

Mốc video mới: Cọ/Tẩy/Xóa mask **07:16–08:25**, bảo vệ điểm ảnh **08:34–10:13**. [Validation hiện hành](../assets/full_voice_demo/validation.json), [đối chiếu ASR](../assets/full_voice_demo/speech-review.json), [hash bảng DP](../assets/markdown_voice_demo/manifest.json). Chỉ cập nhật sản xuất video và tài liệu liên quan; không chạy lại hay cấp lại PASS cho bộ QA ứng dụng lịch sử. Word/PDF giữ nguyên và bộ bàn giao kèm ghi chú thời lượng mới.


## Bổ sung demo bảo vệ — 13/10/2026

Ứng dụng đã thêm ví dụ bảo vệ trên IMG-05 thật, chạy cùng Worker của ảnh đang xử lý. Kiểm tra Chrome local: seam chưa mask `[3,3,2,2,1]`, cost 1255,343; mask (2,2) cho seam `[2,1,0,0,1]`, cost 1305,155, ô D(2,2) = ∞. Xóa seam giữ RGBA và mask của pixel tại (1,2), kích thước 3 × 5. Bảo vệ cả hàng 2 báo không có seam, giữ ảnh 4 × 5. Không thấy lỗi console trong luồng này.

Vitest chạy lại **37/37** bằng `npm.cmd test -- --exclude 'submission/**'`; TypeScript và build đạt. Video bổ sung 72 giây giải mã đủ 2160 frame. [Bằng chứng](../assets/protection_demo/validation.json) và [kịch bản](../reference/demo.md).

Đây là kiểm tra riêng của lượt bổ sung. Bộ 97 phép runner, 33 ca UI và benchmark bên dưới vẫn thuộc 06/10; không tự áp dụng PASS của snapshot cũ cho App mới. `tools/check_workspace.py` giữ hash gốc và báo STALE khi source khác. Video chính cập nhật 14/10 dài 553,89 giây, dùng cùng giọng tiếng Việt cục bộ cho 49 đoạn; phần bảo vệ tại 06:02–07:41 có lời đầy đủ. Giải mã đủ 16.614 frame và toàn bộ audio; âm thanh của cả 49 đoạn đối chiếu với nguồn giọng mới đạt, lệch tối đa 0,121 giây. Rà riêng sáu cảnh thao tác Cọ/Tẩy/Xóa mask; các cảnh DP và bảo vệ đã kiểm tra được giữ lại. ASR cục bộ đối chiếu 17 đoạn, có giới hạn nhận dạng; chưa nghe duyệt thủ công. Mask thật sau cọ là hai pixel; sau tẩy còn một; Xóa mask đưa về không. RGB và kích thước ảnh không đổi, không có lỗi runtime. [Bằng chứng](../assets/brush_eraser_demo/validation.json). Bản MP4 trước khi ghép lưu riêng trong .work. Word/PDF chưa được biên tập lại trong lượt này, thông tin video cập nhật nằm ở media/README.md và docs/testing/protection_demo.md. Chưa deploy thay đổi lên Vercel.

## Hồ sơ QA gốc

Mốc kết quả: 2026-10-06T12:51:07.202Z (UTC).

- Typecheck và production build: xem `qa/results/gates.json` cùng log.
- Vitest: 37/37 ca qua.
- Runner dữ liệu: 97/97 mục qua; gồm integrity, ca hướng, ca sai và biến đổi.
- UI Chrome: 33/33 ca qua.
- 12 cấu hình benchmark lõi, 3 cấu hình LearningSession; lưu toàn bộ mẫu thô.
- DEF-01 và ENV-01 có bằng chứng trước sửa và ca kiểm tra lại.

Chi tiết hiện tại nằm trong [evaluation.md](evaluation.md), [test_plan.md](test_plan.md), [testcase_catalog.md](testcase_catalog.md) và [qa/README.md](../../qa/README.md). Các kết quả 37 ca/UX của phiên trước vẫn được tường thuật trong `development_ai_report.md`; đánh giá này là mốc kiểm tra mới.

MAN-01…MAN-04 chưa chạy. Chưa đo FPS, peak memory, cảm ứng thật hoặc các trình duyệt khác; không coi kết quả tự động là xác nhận toàn bộ bộ nộp hoàn thiện.

