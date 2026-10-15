import { useEffect, useState } from "react";
import type { Raster } from "./core";

export type ProtectionMode = "baseline" | "protected" | "remove" | "blocked";
type Result = { seam: number[]; cost: number };

export default function ProtectionDemo({ source, image, result, phase, disabled, onRun }: {
  source: Raster; image: Raster | null; result: Result | null; phase?: string;
  disabled: boolean; onRun: (mode: ProtectionMode) => void;
}) {
  const [baseline, setBaseline] = useState<Result | null>(null);
  const [protectedResult, setProtectedResult] = useState<Result | null>(null);
  useEffect(() => { setBaseline(null); setProtectedResult(null); }, [source]);
  useEffect(() => {
    if (!image || image.data !== source.data || !result) return;
    const count = image.mask.reduce((sum, value) => sum + value, 0);
    if (count === 0) setBaseline(result);
    if (count === 1 && image.mask[2 * image.width + 2]) setProtectedResult(result);
  }, [image, result, source]);
  const retainedIndex = image?.width === source.width - 1 && image.height === source.height
    ? image.mask.findIndex(value => value === 1) ?? -1 : -1;
  const retained = retainedIndex >= 0 && image && [0, 1, 2, 3].every(channel =>
    image.data[retainedIndex * 4 + channel] === source.data[(2 * source.width + 2) * 4 + channel]);
  const describe = (value: Result | null) => value
    ? `[${value.seam.join(", ")}] · cost ${value.cost.toFixed(3)}` : "Chưa chạy";
  return <section className="panel protection-demo" aria-label="Ví dụ bảo vệ điểm ảnh">
    <h3>Bảo vệ điểm ảnh: cùng ảnh, khác mask</h3>
    <p>Ảnh thật IMG-05, 4 × 5 pixel. Tọa độ bắt đầu từ 0. Mỗi nút chạy DP trên ảnh gốc này; mask là phần đầu vào thay đổi.</p>
    <div className="control-row">
      <button disabled={disabled} onClick={() => onRun("baseline")}>1. Chạy chưa bảo vệ</button>
      <button disabled={disabled} onClick={() => onRun("protected")}>2. Bảo vệ pixel (2,2)</button>
      <button disabled={disabled || !protectedResult} onClick={() => onRun("remove")}>3. Xóa seam, giữ pixel</button>
      <button disabled={disabled} onClick={() => onRun("blocked")}>4. Bảo vệ cả hàng 2</button>
    </div>
    <dl className="protection-comparison">
      <div><dt>Chưa bảo vệ</dt><dd>{describe(baseline)}</dd></div>
      <div><dt>Bảo vệ (2,2)</dt><dd>{describe(protectedResult)}</dd></div>
    </dl>
    <p className="protection-evidence" role="status">
      {retained ? `Sau xóa: ${image!.width} × ${image!.height}; pixel bảo vệ tại (${retainedIndex % image!.width},${Math.floor(retainedIndex / image!.width)}) giữ nguyên RGBA và mask.`
        : phase === "blocked" ? "Cả hàng 2 được bảo vệ: không có seam dọc hợp lệ. Ảnh giữ nguyên; ứng dụng không xóa pixel bảo vệ."
        : protectedResult ? `Lượt bảo vệ đã lưu: seam ${protectedResult.seam[2] === 2 ? "đi qua" : "tránh"} pixel (2,2). Xem mask, bảng D và đường seam trên chính ảnh bên dưới.`
        : "Chạy bước 1 để thấy seam ban đầu, rồi bước 2 để đối chiếu. Kết quả chỉ hiện sau khi DP chạy xong."}
    </p>
    <p>Mask hồng là bảo vệ cứng: DP không được đi qua. Ẩn lớp Mask chỉ đổi cách nhìn. Với ảnh của bạn, dùng Cọ vẽ / Tẩy rồi chạy lại DP.</p>
  </section>;
}
