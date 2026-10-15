# Thuyết minh và video

- [video_demo.mp4](video_demo.mp4): video chính hiện hành, **553,89 giây (9 phút 14 giây)**, H.264 1600 × 1200, 30 fps, AAC. Toàn bộ 49 đoạn dùng cùng giọng tiếng Việt **VieNeu v3 Turbo — Hải Đăng**, tổng hợp trên CPU tại máy.
- [thuyet_minh_day_du.md](thuyet_minh_day_du.md): toàn bộ lời đọc, gồm cả sáu đoạn bảo vệ điểm ảnh.
- [voice_demo_full.mp3](voice_demo_full.mp3): âm thanh của video mới.
- [thuyet_minh_bo_sung.md](thuyet_minh_bo_sung.md) và [voice_demo.mp3](voice_demo.mp3): lời và âm thanh nguồn trước cập nhật; MP3 nguồn giữ nguyên.
- [demo_bao_ve_pixel.mp4](demo_bao_ve_pixel.mp4): bản nháp checkpoint 72 giây không lời, giữ riêng để chỉnh tiếp. **Bản có lời đầy đủ là video_demo.mp4.**

Phần Cọ vẽ, Tẩy và Xóa mask được quay thao tác chuột thật tại **04:44–05:53**, có lời đọc từng bước. [Bằng chứng thao tác](../docs/assets/brush_eraser_demo/validation.json) và [kịch bản](../docs/testing/brush_eraser_demo.md) ghi mask 0 → 2 → 1 → 0, seam tránh vùng tô rồi đi qua pixel đã tẩy.

Phần đối chiếu bảo vệ trong video chính nằm tại **06:02–07:41**: seam trước/sau mask, D = ∞, pixel còn nguyên màu và mask sau xóa, rồi hàng bảo vệ chặn mọi seam. Hình đoạn này là ảnh chụp checkpoint thật có chú thích, được giữ để đối chiếu; không phải quay thao tác liên tục. Nút **Ví dụ bảo vệ điểm ảnh** trong app tái hiện trực tiếp cùng bài toán.

Lời thuyết minh không gửi tới dịch vụ TTS. Các model được tải riêng; bước tạo giọng bật chế độ offline và chặn kết nối mạng. Không dùng giọng nguồn để nhân bản. [Hồ sơ xác minh](../docs/assets/full_voice_demo/validation.json) ghi hash, timeline, giải mã đủ 16.614 frame, kiểm tra âm thanh cả 49 đoạn và các checkpoint đã rà hình. [Đối chiếu ASR cục bộ](../docs/assets/full_voice_demo/speech-review.json) xem 17 đoạn, gồm sáu đoạn Cọ/Tẩy và sáu đoạn bảo vệ; ASR có thể nhận sai thuật ngữ và không thay thế nghe duyệt.

Bản 496,6 giây trước bổ sung và bản 568,6 giây chèn không lời được lưu trong `.work`. Công cụ và hướng dẫn tái dựng ở [tools/video](../tools/video/README.md). Model, cache và khung hình sản xuất không thuộc bộ bàn giao. Word/PDF vẫn mô tả mốc video nguồn; bộ bàn giao kèm ghi chú cập nhật video.
