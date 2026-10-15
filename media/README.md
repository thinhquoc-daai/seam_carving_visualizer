# Thuyết minh và video

- [video_demo.mp4](video_demo.mp4): video chính hiện hành, **705,98 giây (11 phút 46 giây)**, H.264 1600 × 1200, 30 fps, AAC. Toàn bộ 55 đoạn dùng cùng giọng tiếng Việt **VieNeu v3 Turbo — Hải Đăng**, tổng hợp trên CPU tại máy.
- [thuyet_minh_day_du.md](thuyet_minh_day_du.md): nguồn lời đọc hiện hành; giữ đúng 55 đoạn, gồm phần DP đã bổ sung và sáu đoạn bảo vệ điểm ảnh. File MD được giữ nguyên khi dựng video.
- [voice_demo_full.mp3](voice_demo_full.mp3): âm thanh của video mới.
- [voice_demo.mp3](voice_demo.mp3): âm thanh nguồn trước cập nhật; MP3 nguồn giữ nguyên.
- [demo_bao_ve_pixel.mp4](demo_bao_ve_pixel.mp4): bản nháp checkpoint 72 giây không lời, giữ riêng để chỉnh tiếp. **Bản có lời đầy đủ là video_demo.mp4.**

Phần Cọ vẽ, Tẩy và Xóa mask được quay thao tác chuột thật tại **07:16–08:25**, có lời đọc từng bước. [Bằng chứng thao tác](../docs/assets/brush_eraser_demo/validation.json) và [kịch bản](../docs/testing/brush_eraser_demo.md) ghi mask 0 → 2 → 1 → 0, seam tránh vùng tô rồi đi qua pixel đã tẩy.

Phần đối chiếu bảo vệ trong video chính nằm tại **08:34–10:13**: seam trước/sau mask, D = ∞, pixel còn nguyên màu và mask sau xóa, rồi hàng bảo vệ chặn mọi seam. Hình đoạn này là ảnh chụp checkpoint thật có chú thích, được giữ để đối chiếu; không phải quay thao tác liên tục. Nút **Ví dụ bảo vệ điểm ảnh** trong app tái hiện trực tiếp cùng bài toán.

Lời thuyết minh không gửi tới dịch vụ TTS. Các model được tải riêng; bước tạo giọng bật chế độ offline và chặn kết nối mạng. Không dùng giọng nguồn để nhân bản. [Hồ sơ xác minh](../docs/assets/full_voice_demo/validation.json) ghi hash, timeline, giải mã đủ 21.176 frame, kiểm tra âm thanh cả 55 đoạn và các checkpoint đã rà hình. [Đối chiếu ASR cục bộ](../docs/assets/full_voice_demo/speech-review.json) xem 27 đoạn, gồm sáu đoạn Cọ/Tẩy và sáu đoạn bảo vệ; ASR có thể nhận sai thuật ngữ và không thay thế nghe duyệt.

Bản trước 9 phút 14 giây được giữ riêng trong `.work/markdown_voice_2026-10-15/previous-video.mp4`. Mười bảng giải thích DP mới dùng ảnh chụp UI thật, được ghi rõ là phần giải thích; [manifest và hash](../docs/assets/markdown_voice_demo/manifest.json). Công cụ và hướng dẫn tái dựng ở [tools/video](../tools/video/README.md). Model, cache và khung hình sản xuất không thuộc bộ bàn giao. Word/PDF vẫn mô tả mốc video nguồn; bộ bàn giao kèm ghi chú cập nhật video.
