# Bộ dữ liệu thử nghiệm bàn giao

Bộ này chứa 26 dataset và các file UI bổ sung. Dữ liệu được tạo bằng `qa/generate.py`, có seed và SHA-256; xem [thiết kế kiểm thử](../docs/testing/test_plan.md), [danh mục testcase](../docs/testing/testcase_catalog.md) và [hướng dẫn chạy](../qa/README.md).

## Định dạng

- `manifest.json`: ID, kích thước, loại dữ liệu, pattern, mask và hash mỗi file. Path trong manifest tính từ thư mục gốc project.
- `data/*.rgba`: 4 byte/pixel theo R,G,B,A; thứ tự hàng, từ trái sang phải và trên xuống dưới.
- `data/*.mask`: 1 byte/pixel, 0 cho phép và 1 bảo vệ, cùng thứ tự RGBA.
- `data/*.energy.json`: E quy định cho nhóm DP; ca này kiểm tra lõi, không dùng E suy từ PNG đi kèm.
- `images/*.png` và JPEG riêng: ảnh có thể đưa vào UI. Chọn IMG/PERF để đối chiếu E từ ảnh thật.
- `masks/*.png`: đen không bảo vệ, trắng bảo vệ; dùng để đối chiếu thủ công. UI không có chức năng upload mask.
- `expected/*.json`: cost và seam từng hướng, loại oracle, hash ảnh/mask sau các lượt xóa. `null` nghĩa không có seam.
- `expected/*.oracle.zlib`: zlib của 20N byte little-endian, với N=W×H: N số Float64 E ảnh gốc, N số Float64 D của hướng đang xét, N số Int32 parent của hướng đó. D/parent hướng ngang dùng tọa độ chuyển vị. Infinity lưu theo IEEE-754; parent chưa có là −1.
- `invalid`: TXT, PNG hỏng và PNG vượt 12 MiB để kiểm tra từ chối đầu vào.

Ca nhỏ dùng vét cạn mọi đường; ca lớn dùng implementation Python riêng của cùng recurrence. Một số ca DP có cost/seam tính tay được kiểm tra trong generator. Runner còn kiểm tra bất biến và 5 quan hệ biến đổi đầu vào.

Ảnh, mask và nhiễu được tạo bằng script, không lấy từ nguồn ảnh bên ngoài. Muốn đổi dữ liệu cần đổi công thức/seed trong generator và sinh lại oracle; không ghi đè expected bằng output của sản phẩm để làm ca kiểm tra qua.

