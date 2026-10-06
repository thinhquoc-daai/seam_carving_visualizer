import { describe, it, expect } from "vitest";
import {
  DpStepper,
  energyOf,
  findSeam,
  removeSeam,
  removeVertical,
  type Raster,
} from "./core";

function raster(
  w: number,
  h: number,
  values?: number[],
  mask?: number[],
): Raster {
  const data = new Uint8ClampedArray(w * h * 4);
  for (let i = 0; i < w * h; i++) {
    data.set([values?.[i] ?? i, 0, 0, 255], i * 4);
  }
  return {
    width: w,
    height: h,
    data,
    mask: Uint8Array.from(mask ?? Array(w * h).fill(0)),
  };
}
function brute(energy: number[], mask: number[], w: number, h: number) {
  let best = Infinity;
  function visit(y: number, x: number, cost: number) {
    if (mask[y * w + x]) return;
    const next = cost + energy[y * w + x];
    if (y === h - 1) {
      best = Math.min(best, next);
      return;
    }
    for (let col = Math.max(0, x - 1); col <= Math.min(w - 1, x + 1); col++)
      visit(y + 1, col, next);
  }
  for (let x = 0; x < w; x++) visit(0, x, 0);
  return best;
}
describe("lõi Seam Carving", () => {
  it("gradient RGB tuần hoàn, ảnh một pixel không sinh NaN", () => {
    const e = energyOf(raster(1, 1, [150]));
    expect([...e]).toEqual([0]);
    expect(
      [...energyOf(raster(3, 1, [0, 100, 200]))].every(Number.isFinite),
    ).toBe(true);
  });
  it("DP khớp vét cạn và đường đi hợp lệ trên nhiều lưới", () => {
    for (let seed = 1; seed <= 40; seed++) {
      const w = 4,
        h = 4,
        energy = Array.from(
          { length: w * h },
          (_, i) => (i * 17 + seed * 13 + i * i) % 11,
        ),
        mask = Array.from({ length: w * h }, (_, i) =>
          (i * 7 + seed * 3) % 13 === 0 ? 1 : 0,
        );
      const result = new DpStepper(
        Float64Array.from(energy),
        Uint8Array.from(mask),
        w,
        h,
      ).finish();
      const expected = brute(energy, mask, w, h);
      expect(result?.cost ?? Infinity).toBe(expected);
      if (result) {
        expect(result.seam).toHaveLength(h);
        result.seam.forEach((x, y) => {
          expect(x).toBeGreaterThanOrEqual(0);
          expect(x).toBeLessThan(w);
          expect(mask[y * w + x]).toBe(0);
          if (y)
            expect(Math.abs(x - result.seam[y - 1])).toBeLessThanOrEqual(1);
        });
      }
    }
  });
  it("phá hòa chọn cột trái nhất", () => {
    const result = new DpStepper(
      new Float64Array(12).fill(1),
      new Uint8Array(12),
      4,
      3,
    ).finish();
    expect(result?.seam).toEqual([0, 0, 0]);
  });
  it("mask chặn toàn bộ, kể cả đường bị chặn giữa chừng", () => {
    expect(
      new DpStepper(
        new Float64Array(9).fill(1),
        Uint8Array.from([0, 0, 0, 1, 1, 1, 0, 0, 0]),
        3,
        3,
      ).finish(),
    ).toBeNull();
    expect(
      findSeam(raster(2, 2, [1, 2, 3, 4], [1, 1, 1, 1]), "vertical"),
    ).toBeNull();
  });
  it("xóa dọc giữ đúng pixel và mask", () => {
    const image = raster(3, 2, [10, 20, 30, 40, 50, 60], [1, 0, 0, 0, 0, 1]);
    const next = removeVertical(image, [1, 1]);
    expect([next.width, next.height]).toEqual([2, 2]);
    expect([0, 1, 2, 3].map((i) => next.data[i * 4])).toEqual([10, 30, 40, 60]);
    expect([...next.mask]).toEqual([1, 0, 0, 1]);
    expect(() => removeVertical(image, [0, 0])).toThrow("bảo vệ");
  });
  it("xóa ngang bằng chuyển vị, cập nhật mask qua nhiều lượt", () => {
    const image = raster(
      3,
      3,
      [1, 2, 3, 4, 5, 6, 7, 8, 9],
      [0, 0, 0, 0, 1, 0, 0, 0, 0],
    );
    const once = removeSeam(image, [0, 0, 0], "horizontal");
    expect([once.width, once.height]).toEqual([3, 2]);
    expect([0, 1, 2, 3, 4, 5].map((i) => once.data[i * 4])).toEqual([
      4, 5, 6, 7, 8, 9,
    ]);
    expect(once.mask[1]).toBe(1);
    const twice = removeSeam(once, [1, 1, 1], "horizontal");
    expect([twice.width, twice.height]).toEqual([3, 1]);
    expect(twice.mask.length).toBe(3);
    expect(twice.mask[1]).toBe(1);
    expect(() => removeSeam(once, [0, 0, 0], "horizontal")).toThrow("bảo vệ");
  });
  it("ảnh một hàng/cột và không xóa xuống 0", () => {
    expect(findSeam(raster(3, 1, [10, 20, 30]), "vertical")?.seam).toHaveLength(
      1,
    );
    expect(
      findSeam(raster(1, 3, [10, 20, 30]), "horizontal")?.seam,
    ).toHaveLength(1);
    expect(() => removeVertical(raster(1, 2), [0, 0])).toThrow();
    expect(() => removeSeam(raster(2, 1), [0, 0], "horizontal")).toThrow();
  });
});
