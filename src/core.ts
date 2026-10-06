export type Raster = {
  width: number;
  height: number;
  data: Uint8ClampedArray;
  mask: Uint8Array;
};
export type Direction = "vertical" | "horizontal";
export type SeamResult = {
  seam: number[];
  cost: number;
  dist: Float64Array;
  parent: Int32Array;
  energy: Float64Array;
  width: number;
  height: number;
};
export type CellEvent = {
  kind: "init" | "cell" | "end" | "trace" | "done";
  x: number;
  y: number;
  candidates: { x: number; value: number }[];
  chosen: number;
  value: number;
};
export type InstructionEvent = { source:string; event:CellEvent; complete:boolean; write?:"dist"|"parent"|"trace"; locals:Record<string,number> };

export function energyDetailAt(image: Raster, x: number, y: number) {
  const { width: w, height: h, data } = image;
  if (x < 0 || x >= w || y < 0 || y >= h)
    throw new Error("Pixel ngoài ảnh.");
  const left = (x + w - 1) % w, right = (x + 1) % w;
  const up = (y + h - 1) % h, down = (y + 1) % h;
  const a = 4 * (y * w + left), b = 4 * (y * w + right);
  const c = 4 * (up * w + x), d = 4 * (down * w + x);
  let dx2 = 0, dy2 = 0;
  for (let k = 0; k < 3; k++) {
    dx2 += (data[b + k] - data[a + k]) ** 2;
    dy2 += (data[d + k] - data[c + k]) ** 2;
  }
  return {
    energy: Math.sqrt(dx2 + dy2), dx2, dy2,
    neighbors: [{ x: left, y }, { x: right, y }, { x, y: up }, { x, y: down }],
  };
}
export function energyOf(image: Raster): Float64Array {
  const out = new Float64Array(image.width * image.height);
  for (let y = 0; y < image.height; y++)
    for (let x = 0; x < image.width; x++)
      out[y * image.width + x] = energyDetailAt(image, x, y).energy;
  return out;
}

export class DpStepper {
  readonly dist: Float64Array;
  readonly parent: Int32Array;
  readonly events: CellEvent[] = [];
  readonly width: number;
  readonly height: number;
  private cursor = 0;
  private phase: "fill" | "end" | "trace" | "done" = "fill";
  private endpoint = -1;
  private traceY = -1;
  readonly seam: number[];
  cost = Infinity;
  private fast = false;
  private instructionIterator:Generator<InstructionEvent,CellEvent|null>|null=null;
  constructor(
    readonly energy: Float64Array,
    readonly mask: Uint8Array,
    width: number,
    height: number,
  ) {
    if (
      width < 1 ||
      height < 1 ||
      energy.length !== width * height ||
      mask.length !== width * height
    )
      throw new Error("Lưới không hợp lệ.");
    this.width = width;
    this.height = height;
    this.dist = new Float64Array(width * height).fill(Infinity);
    this.parent = new Int32Array(width * height).fill(-1);
    this.seam = new Array(height).fill(-1);
  }
  get done() {
    return this.phase === "done";
  }
  step(): CellEvent | null {
    this.fast=true;
    try {
      let instruction:InstructionEvent|null;
      while((instruction=this.stepInstruction()))if(instruction.complete)return instruction.event;
      return null;
    } finally { this.fast=false; }
  }
  /** Resume the same algorithm through one executed statement; never replay a computed trace. */
  stepInstruction():InstructionEvent|null {
    this.instructionIterator??=this.executeStep();
    const result=this.instructionIterator.next();
    if(result.done){this.instructionIterator=null;return null;}
    if(result.value.complete){this.instructionIterator.next();this.instructionIterator=null;}
    return result.value;
  }
  private *executeStep():Generator<InstructionEvent,CellEvent|null> {
    if (this.phase === "done") return null;
    const w = this.width,
      h = this.height;
    if (this.phase === "fill") {
      const i = this.cursor++,
        x = i % w,
        y = Math.floor(i / w),
        candidates: { x: number; value: number }[] = [];
      if (!this.fast) yield {source:"const i = this.cursor++,",complete:false,locals:{i,x,y},event:{kind:y===0?"init":"cell",x,y,candidates:[],chosen:-1,value:this.dist[i]}};
      let chosen = -1,
        best = Infinity;
      const emit=(source:string,complete=false,write?:InstructionEvent["write"],extra:Record<string,number>={}):InstructionEvent=>({source,complete,write,locals:{i,x,y,best,chosen,...extra},event:{kind:y===0?"init":"cell",x,y,candidates:candidates.map(c=>({...c})),chosen,value:this.dist[i]}});
      if (!this.fast) yield emit("let chosen = -1,");
      if (!this.mask[i]) {
        if (!this.fast) yield emit("if (!this.mask[i]) {");
        if (y === 0) {
          if (!this.fast) yield emit("if (y === 0) {");
          best = 0;
          if (!this.fast) yield emit("best = 0;");
        }
        else {
          if (!this.fast) yield emit("if (y === 0) {");
          for (let px = Math.max(0, x - 1); px <= Math.min(w - 1, x + 1); px++) {
            if (!this.fast) yield emit("for (let px = Math.max(0, x - 1); px <= Math.min(w - 1, x + 1); px++) {",false,undefined,{px});
            const value = this.dist[(y - 1) * w + px];
            if (!this.fast) yield emit("const value = this.dist[(y - 1) * w + px];",false,undefined,{px,value});
            candidates.push({ x: px, value });
            if (!this.fast) yield emit("candidates.push({ x: px, value });",false,undefined,{px,value});
            if (value < best) {
              if (!this.fast) yield emit("if (value < best) {",false,undefined,{px,value,accepted:1});
              best = value;
              if (!this.fast) yield emit("best = value;",false,undefined,{px,value});
              chosen = px;
              if (!this.fast) yield emit("chosen = px;",false,undefined,{px,value});
            } else {
              if (!this.fast) yield emit("if (value < best) {",false,undefined,{px,value,accepted:0});
            }
          }
        }
        if (Number.isFinite(best)) {
          if (!this.fast) yield emit("if (Number.isFinite(best)) {");
          this.dist[i] = this.energy[i] + best;
          if (!this.fast) yield emit("this.dist[i] = this.energy[i] + best;",false,"dist");
          this.parent[i] = chosen;
          if (!this.fast) yield emit("this.parent[i] = chosen;",false,"parent");
        } else {
          if (!this.fast) yield emit("if (Number.isFinite(best)) {");
        }
      } else {
        if (!this.fast) yield emit("if (!this.mask[i]) {");
      }
      if (this.cursor === w * h) this.phase = "end";
      yield emit('if (this.cursor === w * h) this.phase = "end";',true);
      return {
        kind: y === 0 ? "init" : "cell",
        x,
        y,
        candidates,
        chosen,
        value: this.dist[i],
      };
    }
    if (this.phase === "end") {
      let x = -1;
      const emit=(source:string,complete=false,extra:Record<string,number>={}):InstructionEvent=>({source,complete,locals:{x,cost:this.cost,...extra},event:{kind:"end",x,y:h-1,candidates:[],chosen:x,value:this.cost}});
      if (!this.fast) yield emit("let x = -1;");
      for (let col = 0; col < w; col++) {
        if (!this.fast) yield emit("for (let col = 0; col < w; col++) {",false,{col});
        const value = this.dist[(h - 1) * w + col];
        if (!this.fast) yield emit("const value = this.dist[(h - 1) * w + col];",false,{col,value});
        if (value < this.cost) {
          if (!this.fast) yield emit("if (value < this.cost) {",false,{col,value});
          this.cost = value;
          if (!this.fast) yield emit("this.cost = value;",false,{col,value});
          x = col;
          if (!this.fast) yield emit("x = col;",false,{col,value});
        } else {
          if (!this.fast) yield emit("if (value < this.cost) {",false,{col,value});
        }
      }
      this.endpoint = x;
      if (!this.fast) yield emit("this.endpoint = x;");
      this.traceY = h - 1;
      if (!this.fast) yield emit("this.traceY = h - 1;");
      this.phase = x < 0 ? "done" : "trace";
      yield emit('this.phase = x < 0 ? "done" : "trace";',true);
      return {
        kind: "end",
        x,
        y: h - 1,
        candidates: [],
        chosen: x,
        value: this.cost,
      };
    }
    const y = this.traceY--,
      x = this.endpoint;
    const emit=(source:string,complete=false,write?:InstructionEvent["write"]):InstructionEvent=>({source,complete,write,locals:{x,y,endpoint:this.endpoint,traceY:this.traceY},event:{kind:"trace",x,y,candidates:[],chosen:x,value:this.dist[y*w+x]}});
    if (!this.fast) yield emit("const y = this.traceY--,");
    this.seam[y] = x;
    if (!this.fast) yield emit("this.seam[y] = x;",false,"trace");
    this.endpoint = this.parent[y * w + x];
    if (!this.fast) yield emit("this.endpoint = this.parent[y * w + x];");
    if (this.traceY < 0) this.phase = "done";
    yield emit('if (this.traceY < 0) this.phase = "done";',true);
    return {
      kind: "trace",
      x,
      y,
      candidates: [],
      chosen: x,
      value: this.dist[y * w + x],
    };
  }
  finish() {
    while (!this.done) this.step();
    return this.result();
  }
  result(): SeamResult | null {
    if (!this.done) throw new Error("DP chưa hoàn thành.");
    return Number.isFinite(this.cost)
      ? {
          seam: this.seam,
          cost: this.cost,
          dist: this.dist,
          parent: this.parent,
          energy: this.energy,
          width: this.width,
          height: this.height,
        }
      : null;
  }
}

export function transpose(image: Raster): Raster {
  const { width: w, height: h } = image,
    data = new Uint8ClampedArray(image.data.length),
    mask = new Uint8Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const from = y * w + x,
        to = x * h + y;
      mask[to] = image.mask[from];
      data.set(image.data.subarray(4 * from, 4 * from + 4), 4 * to);
    }
  return { width: h, height: w, data, mask };
}
export function findSeam(
  image: Raster,
  direction: Direction,
  providedEnergy?: Float64Array,
): SeamResult | null {
  const oriented = direction === "vertical" ? image : transpose(image);
  const energy = providedEnergy
    ? direction === "vertical"
      ? providedEnergy
      : transposeValues(providedEnergy, image.width, image.height)
    : energyOf(oriented);
  return new DpStepper(
    energy,
    oriented.mask,
    oriented.width,
    oriented.height,
  ).finish();
}
export function transposeValues(
  values: Float64Array,
  w: number,
  h: number,
): Float64Array {
  const result = new Float64Array(values.length);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) result[x * h + y] = values[y * w + x];
  return result;
}
export function removeVertical(image: Raster, seam: number[]): Raster {
  const { width: w, height: h } = image;
  if (w <= 1 || seam.length !== h) throw new Error("Không thể xóa seam dọc.");
  const data = new Uint8ClampedArray((w - 1) * h * 4),
    mask = new Uint8Array((w - 1) * h);
  for (let y = 0; y < h; y++) {
    const s = seam[y];
    if (
      !Number.isInteger(s) ||
      s < 0 ||
      s >= w ||
      (y > 0 && Math.abs(s - seam[y - 1]) > 1) ||
      image.mask[y * w + s]
    )
      throw new Error("Seam không hợp lệ hoặc cắt vùng bảo vệ.");
    for (let x = 0; x < w - 1; x++) {
      const from = y * w + x + (x >= s ? 1 : 0),
        to = y * (w - 1) + x;
      data.set(image.data.subarray(4 * from, 4 * from + 4), 4 * to);
      mask[to] = image.mask[from];
    }
  }
  return { width: w - 1, height: h, data, mask };
}
export function removeSeam(
  image: Raster,
  seam: number[],
  direction: Direction,
): Raster {
  return direction === "vertical"
    ? removeVertical(image, seam)
    : transpose(removeVertical(transpose(image), seam));
}
