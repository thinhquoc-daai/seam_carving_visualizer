# Công cụ sản xuất video

Chạy từ gốc project. `capture.py` dùng Chrome riêng tại cổng 9241 và ứng dụng tại 127.0.0.1:5173. Dùng profile riêng vì script thay đổi trạng thái demo.

```powershell
Start-Process -FilePath 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList '--headless=new','--remote-debugging-port=9241',"--user-data-dir=$PWD/.work/voice_video/chrome-profile",'http://127.0.0.1:5173/' -WindowStyle Hidden
python tools/video/transcribe_voice.py
python tools/video/record_voice.py
python tools/video/encode_voice.py
python tools/video/verify_voice.py
```

`record_voice.py` là recipe theo âm thanh hiện hành, không tự thích nghi với lời đọc mới. `resume_voice.py` và `extra_views.py` phục vụ phiên ghi hiện tại. Khi đổi lời đọc, phải chỉnh cue và kiểm tra lại dữ liệu UI; không lấy bản chép ASR làm phụ đề nguyên văn.

- `.work/voice_video/`: khung hình, cue, transcript và dữ liệu kiểm tra.
- `.work/models/model-small/`: model ASR cục bộ, cần trước khi chạy transcribe.
- `.work/runtime/video-tools/`: dependency đã chuẩn bị; nếu không có, cài `requirements.txt`.
- `media/`: âm thanh nguồn và MP4 cuối.

ASR và dựng phim chạy cục bộ. Dependency, model, profile và khung hình không thuộc bộ nộp. Kiểm tra cue trước khi encode; chạy verify sau khi dựng.

## Lời đọc toàn bộ bằng một giọng tiếng Việt

`full_voice_demo.py` dùng **VieNeu v3 Turbo, preset Hải Đăng**, backend ONNX trên CPU. Không dùng audio của người thực hiện làm mẫu giọng. Tải thư viện bằng `requirements-local-tts.txt` vào `.work/runtime/vieneu/`, rồi chạy `download_local_voice.py` để tải riêng các trọng số công khai. Script tải không đọc lời thuyết minh.

```powershell
python tools/video/download_local_voice.py
python tools/video/full_voice_demo.py --tts-only
python tools/video/record_brush_eraser.py
python tools/video/review_full_voice.py
python tools/video/full_voice_demo.py
python tools/video/finalize_full_voice.py
```

Khi tổng hợp, script bật `HF_HUB_OFFLINE=1` và chặn kết nối socket. Lời đọc trong `media/thuyet_minh_day_du.md` được chia thành 49 đoạn, căn theo footage thật. Sáu đoạn Cọ vẽ/Tẩy/Xóa mask quay chuyển động chuột thật; sáu đoạn so sánh bảo vệ dùng checkpoint thật có chú thích. Nguồn giọng và hình cũ được giữ trong `.work`, không ghi đè MP3 nguồn. `review_full_voice.py` dùng Whisper cục bộ để đối chiếu 17 đoạn, gồm toàn bộ hai nhóm này; ASR chỉ là kiểm tra hỗ trợ, có thể nhận sai thuật ngữ và không thay thế việc nghe duyệt.

`record_brush_eraser.py` cần Vite ở 127.0.0.1:5173 và Chrome riêng với cổng debug 9242, profile `.work/brush_eraser_video/chrome-profile`. Nó nạp testcase rồi gửi mouse press/move/release; không gán mask bằng JavaScript hay nút preset. Worker cung cấp mask/seam để kiểm chứng 0 → 2 → 1 → 0 pixel bảo vệ, hai đường seam và RGB giữ nguyên. Recording được zoom/cắt camera ở phần công cụ để nhìn rõ thao tác.

`finalize_full_voice.py` đối chiếu mẫu sóng âm thanh của từng đoạn trong MP4 với WAV nguồn. Sau khi chạy phải rà các hình checkpoint trong `.work/full_voice_brush_demo/review-*.png` trước khi ghi trạng thái PASS có phạm vi kiểm tra vào validation; không dùng PASS kỹ thuật để khẳng định đã nghe duyệt. Bản 44 đoạn trước khi thêm Cọ/Tẩy được giữ trong `.work/full_voice_demo`.

Tham khảo: [VieNeu SDK cục bộ](https://docs.vieneu.io/vi/docs/sdk/standard-mode/), [mô hình v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo), [codec](https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX). Hash các mô hình dùng để dựng nằm trong hồ sơ xác minh video.
