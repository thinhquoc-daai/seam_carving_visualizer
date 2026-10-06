import { describe, expect, it } from "vitest";
import { energyOf, findSeam, removeSeam, type Direction, type Raster } from "./core";
import { LearningSession } from "./learningSession";

function sample(mask: number[] = Array(12).fill(0)): Raster {
  const values = [2, 19, 34, 61, 101, 3, 240, 22, 14, 117, 90, 5];
  const data = new Uint8ClampedArray(12 * 4);
  values.forEach((value, i) => data.set([value, (value * 3) % 256, (value * 7) % 256, 255], i * 4));
  return { width: 4, height: 3, data, mask: Uint8Array.from(mask) };
}

function complete(image: Raster, direction: Direction, batchSize: number) {
  const session = new LearningSession(image, direction);
  const energy = new Float64Array(image.width * image.height).fill(NaN);
  const dist = new Float64Array(image.width * image.height).fill(NaN);
  const trace: { x: number; y: number }[] = [];
  let last;
  do {
    last = session.advance(batchSize);
    for (const u of last.energyUpdates) energy[u.index] = u.value;
    for (const u of last.dpUpdates) dist[u.index] = u.value;
    trace.push(...last.traceUpdates);
  } while (last.phase !== "done" && last.phase !== "blocked");
  return { energy, dist, trace, last };
}

describe("phiên học tính trực tiếp trên ảnh", () => {
  it("chạy nhanh vẫn trả trạng thái ở từng ranh giới giai đoạn", () => {
    const session = new LearningSession(sample(), "vertical");
    const energy = session.advance(4096);
    expect(energy.phase).toBe("dp");
    expect(energy.energyDone).toBe(12);
    expect(energy.dpDone).toBe(0);
    const dp = session.advance(4096);
    expect(dp.phase).toBe("choose");
    expect(dp.dpDone).toBe(12);
    expect(dp.traceDone).toBe(0);
    expect(session.advance(4096).phase).toBe("trace");
    expect(session.advance(4096).phase).toBe("done");
  });
  it("mỗi bước đơn chỉ tính một pixel; DP không có trước khi E hoàn tất", () => {
    const image = sample(), session = new LearningSession(image, "vertical");
    const expected = energyOf(image);
    for (let i = 0; i < 12; i++) {
      const batch = session.advance(1);
      expect(batch.energyUpdates).toEqual([{ index: i, value: expected[i] }]);
      expect(batch.dpUpdates).toHaveLength(0);
      expect(batch.energyDone).toBe(i + 1);
      expect(batch.dpDone).toBe(0);
      expect(batch.lastEvent?.x).toBe(i % 4);
      expect(batch.lastEvent?.y).toBe(Math.floor(i / 4));
    }
    const firstDp = session.advance(1);
    expect(firstDp.energyUpdates).toHaveLength(0);
    expect(firstDp.dpUpdates).toHaveLength(1);
    expect(firstDp.lastEvent?.kind).toBe("init");
  });

  for (const direction of ["vertical", "horizontal"] as const) {
    it(`chuẩn bị E ${direction} không chạy trước bất kỳ ô DP nào`, () => {
      const image=sample(),session=new LearningSession(image,direction);
      const batch=session.prepareEnergy();
      expect(batch.phase).toBe("dp");
      expect(batch.energyDone).toBe(12);
      expect(batch.dpDone).toBe(0);
      expect(batch.dpUpdates).toEqual([]);
      expect(batch.lastEvent).toBeNull();
      expect(batch.energyUpdates.map(item=>item.value)).toEqual([...energyOf(image)]);
      expect(()=>session.prepareEnergy()).toThrow();
      const first=session.advance(1);
      expect(first.dpDone).toBe(1);
      expect(first.lastEvent?.kind).toBe("init");
      expect(first.lastEvent?.x).toBe(0);expect(first.lastEvent?.y).toBe(0);
    });
    it(`đường tiền nhiệm trực quan ${direction} khớp tổng năng lượng DP và mask`, () => {
      const image = sample([0,0,0,0,0,1,0,0,0,0,0,0]);
      const session = new LearningSession(image,direction), energy=energyOf(image);
      let batch;
      do {
        batch=session.advance(1);
        const event=batch.lastEvent;
        if(!event || (event.kind!=="init" && event.kind!=="cell"))continue;
        const paths=[...event.candidates.map(p=>({point:p,value:p.value,path:p.path})),{point:event,value:event.value,path:event.optimalPath}];
        for(const {point,value,path} of paths){
          expect(path).toBeDefined();
          if(!Number.isFinite(value)){expect(path).toEqual([]);continue;}
          expect(path?.at(-1)).toEqual({x:point.x,y:point.y});
          expect(path?.length).toBe((direction==="vertical"?point.y:point.x)+1);
          let sum=0;
          path!.forEach((p,i)=>{
            expect(image.mask[p.y*image.width+p.x]).toBe(0);
            sum+=energy[p.y*image.width+p.x];
            if(i){const before=path![i-1];expect(direction==="vertical"?p.y-before.y:p.x-before.x).toBe(1);expect(Math.abs(direction==="vertical"?p.x-before.x:p.y-before.y)).toBeLessThanOrEqual(1);}
          });
          expect(sum).toBeCloseTo(value,10);
        }
        if(event.chosen){const chosen=event.candidates.find(p=>p.x===event.chosen!.x&&p.y===event.chosen!.y)!;expect(event.optimalPath).toEqual([...chosen.path!,{x:event.x,y:event.y}]);}
      }while(batch.phase!=="done"&&batch.phase!=="blocked");
    });
    it(`tính lại trên ảnh sau mỗi lần xóa ${direction}`, () => {
      let actual = sample(), reference = sample();
      for (let round = 0; round < 2; round++) {
        const pixelsBefore = actual.width * actual.height;
        const run = complete(actual, direction, 4096);
        const seam = Array(direction === "vertical" ? actual.height : actual.width).fill(-1);
        for (const { x, y } of run.trace) seam[direction === "vertical" ? y : x] = direction === "vertical" ? x : y;
        const expected = findSeam(reference, direction)!;
        expect(seam).toEqual(expected.seam);
        expect(run.last.energyDone).toBe(pixelsBefore);
        expect(run.last.dpDone).toBe(pixelsBefore);
        actual = removeSeam(actual, seam, direction);
        reference = removeSeam(reference, expected.seam, direction);
        expect([...actual.data]).toEqual([...reference.data]);
        expect([...actual.mask]).toEqual([...reference.mask]);
      }
      expect(direction === "vertical" ? actual.width : actual.height).toBe(direction === "vertical" ? 2 : 1);
    });
    it(`mọi bước DP và truy vết ${direction} khớp lời giải thật`, () => {
      const image = sample([0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0]);
      const result = complete(image, direction, 5);
      const reference = findSeam(image, direction)!;
      expect([...result.energy]).toEqual([...energyOf(image)]);
      expect(result.last.energyDone).toBe(12);
      expect(result.last.dpDone).toBe(12);
      expect(result.last.cost).toBe(reference.cost);
      expect(result.last.phase).toBe("done");
      for (let y = 0; y < 3; y++) for (let x = 0; x < 4; x++) {
        const actual = result.dist[y * 4 + x];
        const expected = direction === "vertical" ? reference.dist[y * 4 + x] : reference.dist[x * 3 + y];
        expect(actual).toBe(expected);
      }
      expect(result.trace).toHaveLength(direction === "vertical" ? 3 : 4);
      for (const { x, y } of result.trace) {
        expect(image.mask[y * 4 + x]).toBe(0);
        expect(direction === "vertical" ? reference.seam[y] : reference.seam[x]).toBe(direction === "vertical" ? x : y);
      }
    });
  }

  it("mask chặn hết thì kết thúc mà không truy vết", () => {
    const result = complete(sample(Array(12).fill(1)), "vertical", 100);
    expect(result.last.phase).toBe("blocked");
    expect(result.last.cost).toBeNull();
    expect(result.last.dpDone).toBe(12);
    expect(result.trace).toHaveLength(0);
    expect(result.dist.every(v => v === Infinity)).toBe(true);
  });
});
