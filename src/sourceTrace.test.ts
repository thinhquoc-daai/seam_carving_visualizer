import { describe, expect, it } from "vitest";
import { sourceTrace } from "./sourceTrace";
import type { LiveEvent } from "./learningSession";
import { LearningSession } from "./learningSession";

describe("đoạn mã nguồn gắn với lần chạy", () => {
  for (const kind of ["energy", "init", "cell", "end", "trace"] as const) {
    it(`hiển thị dòng core.ts thực sự chạy ở giai đoạn ${kind}`, () => {
      const event: LiveEvent = { kind, x: 1, y: 1, value: 2, chosen: null, candidates: [] };
      const lines = sourceTrace(event, false);
      expect(lines.length).toBeGreaterThan(0);
      expect(lines.some(line => line.active)).toBe(true);
      expect(lines.every(line => line.number > 0)).toBe(true);
    });
  }
  it("chỉ dòng kiểm tra mask khi pixel bị bảo vệ", () => {
    const lines = sourceTrace({ kind: "cell", x: 0, y: 1, value: Infinity, chosen: null, candidates: [] }, true);
    expect(lines.find(line => line.active)?.code).toContain("if (!this.mask[i])");
  });
  it("không tô dòng ghi D nếu mọi tiền nhiệm đều không khả thi", () => {
    const lines = sourceTrace({ kind: "cell", x: 0, y: 1, value: Infinity, chosen: null, candidates: [{ x: 0, y: 0, value: Infinity }] }, false);
    expect(lines.filter(line => line.active).map(line => line.code).join("\n")).toContain("if (Number.isFinite(best))");
    expect(lines.find(line => line.code.includes("this.dist[i] ="))?.active).toBe(false);
  });
  it("chưa chạy và giữ seam thì không giả lập dòng đang thực thi", () => {
    expect(sourceTrace(null, false).some(line => line.active)).toBe(false);
    const event: LiveEvent = { kind: "trace", x: 0, y: 0, value: 0, chosen: null, candidates: [] };
    expect(sourceTrace(event, false, "seam").some(line => line.active)).toBe(false);
    expect(sourceTrace(event, false, "complete").some(line => line.active)).toBe(false);
  });
  it("sau xóa hiển thị mã chép ảnh/mask và đúng nhánh dọc hoặc ngang", () => {
    for (const direction of ["vertical", "horizontal"] as const) {
      const active = sourceTrace(null, false, "removed", direction).filter(line => line.active).map(line => line.code).join("\n");
      expect(active).toContain("data.set");
      expect(active).toContain("mask[to]");
      expect(active).toContain(direction === "vertical" ? "? removeVertical(image, seam)" : ": transpose(removeVertical(transpose(image), seam))");
      expect(active).not.toContain("this.endpoint");
    }
  });
  it("ở ranh giới giai đoạn dùng sự kiện vừa thực hiện thay vì giai đoạn tiếp theo", () => {
    const session = new LearningSession({width:2,height:2,data:new Uint8ClampedArray(16),mask:new Uint8Array(4)}, "vertical");
    const energy = session.advance(4096);
    expect(energy.phase).toBe("dp");
    expect(sourceTrace(energy.lastEvent, false).find(line => line.active)?.code).toContain("Math.sqrt");
    const dp = session.advance(4096);
    expect(dp.phase).toBe("choose");
    expect(sourceTrace(dp.lastEvent, false).find(line => line.active)?.code).toContain("this.dist[i] =");
    const end = session.advance(4096);
    expect(end.phase).toBe("trace");
    expect(sourceTrace(end.lastEvent, false).find(line => line.active)?.code).toContain("this.phase = x < 0");
  });
});
