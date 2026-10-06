import { describe, expect, it } from "vitest";
import { canvasPixel, fitScale, focusWindowOrigin, viewportDisplayRect } from "./geometry";

describe("tọa độ pixel trên ảnh thật", () => {
  it("giữ nguyên pixel được chọn khi ảnh zoom hoặc cuộn", () => {
    const base = canvasPixel(270, 135, { left: 120, top: 60, width: 300, height: 150 }, 100, 50);
    const zoomed = canvasPixel(420, 210, { left: 120, top: 60, width: 600, height: 300 }, 100, 50);
    const scrolled = canvasPixel(220, 210, { left: -80, top: 60, width: 600, height: 300 }, 100, 50);
    expect(base).toEqual({ x: 50, y: 25 });
    expect(zoomed).toEqual(base);
    expect(scrolled).toEqual(base);
    expect(fitScale(300, 150, 100, 50)).toBe(3);
    expect(focusWindowOrigin(50, 25, 100, 50, 8, 6)).toEqual({ x: 46, y: 22 });
    expect(focusWindowOrigin(99, 49, 100, 50, 8, 6)).toEqual({ x: 92, y: 44 });
    expect(viewportDisplayRect(20, 10, 8, 6, 100, 50, 200, 100)).toEqual({ left: 40, top: 20, width: 16, height: 12 });
  });
});
