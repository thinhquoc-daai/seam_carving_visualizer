import coreSource from "./core.ts?raw";
import type { LiveEvent } from "./learningSession";
import type { Direction } from "./core";

const source = coreSource.split(/\r?\n/);
export type SourceLine = { number: number; code: string; active: boolean };

/** Trích trực tiếp các dòng đang chạy trong core.ts, không chép lại mã giả. */
export type CodeStage = "computing" | "seam" | "removed" | "complete" | "blocked";
export function sourceTrace(event: LiveEvent | null, protectedPixel: boolean, stage: CodeStage = "computing", direction: Direction = "vertical", idleKind: LiveEvent["kind"] = "energy"): SourceLine[] {
  const kind = event?.kind ?? idleKind;
  if(event?.execution){
    const first=source.findIndex(line=>line.includes('private *executeStep()'));
    const last=source.findIndex((line,i)=>i>first&&line.includes('  finish() {'));
    const start=kind==="end"?source.findIndex((line,i)=>i>first&&line.trim()==='if (this.phase === "end") {'):kind==="trace"?source.findIndex((line,i)=>i>first&&line.trim()==='const y = this.traceY--,'):first;
    const active=source.findIndex((line,i)=>i>=start&&i<last&&line.trim()===event.execution!.source);
    if(active<0)throw new Error(`Không tìm thấy dòng thực thi: ${event.execution.source}`);
    return source.slice(first,last).map((code,i)=>({number:first+i+1,code,active:(stage==="computing"||stage==="blocked")&&first+i===active})).filter(line=>!line.code.includes("yield ")&&!line.code.includes("const emit="));
  }
  const [start, stop, activeText] = stage === "removed"
    ? ["export function removeVertical", "export function removeSeam", "data.set(image.data.subarray"]
    : kind === "energy"
    ? ["  const left =", "export function energyOf", "energy: Math.sqrt(dx2 + dy2)"]
    : kind === "init"
      ? ["      if (!this.mask[i]) {", "      if (this.cursor ===", protectedPixel ? "if (!this.mask[i])" : "this.dist[i] = this.energy[i] + best"]
      : kind === "cell"
        ? ["      if (!this.mask[i]) {", "      if (this.cursor ===", protectedPixel ? "if (!this.mask[i])" : !Number.isFinite(event?.value) ? "if (Number.isFinite(best))" : "this.dist[i] = this.energy[i] + best"]
        : kind === "end"
          ? ["    if (this.phase === \"end\") {", "    const y = this.traceY--", "this.phase = x < 0"]
          : ["    const y = this.traceY--", "  finish() {", "this.endpoint = this.parent"];
  const first = source.findIndex(line => line.includes(start));
  const last = stage === "removed" ? source.length : source.findIndex((line, i) => i > first && line.includes(stop));
  if (first < 0 || last < 0) throw new Error("Không tìm thấy đoạn mã thuật toán trong core.ts.");
  return source.slice(first, last).map((code, i) => ({
    number: first + i + 1,
    code,
    active: stage === "removed"
      ? code.includes(activeText) || code.includes("mask[to] = image.mask[from]") || code.includes(direction === "vertical" ? "? removeVertical(image, seam)" : ": transpose(removeVertical(transpose(image), seam))")
      : !!event && (stage === "computing" || stage === "blocked") && code.includes(activeText),
  })).filter(line=>!line.code.includes("yield ")&&!line.code.includes("const emit="));
}
