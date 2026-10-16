import { useCallback, useEffect, useRef, useState } from "react";
import type { Direction, Raster } from "./core";
import { focusWindowOrigin } from "./geometry";
import type { LearningBatch, LiveEvent, LivePhase } from "./learningSession";
import { sourceTrace, type CodeStage } from "./sourceTrace";
import DecisionStep from "./DecisionStep";

export type LessonFocus = { image: Raster; x: number; y: number };
export type LessonViewport = { image: Raster; direction: Direction; x: number; y: number; width: number; height: number };
type Props = {
  image: Raster | null; direction: Direction; canEdit: boolean; focus: LessonFocus | null;
  onViewportChange: (v: LessonViewport) => void; onToggleMask: (x: number, y: number) => void;
  onShowSeam: (image: Raster, direction: Direction, seam: number[], cost: number, energy: Float64Array) => void;
  onLiveEvent?: (image: Raster | null, event: LiveEvent | null, batch: LearningBatch | null) => void;
  runRequest: number;
  stopRequest: number;
  externalActive: boolean;
  externalPaused: boolean;
  workflowStage?: CodeStage;
  onRunError: (message: string) => void;
  onBusyChange?: (busy: boolean) => void;
};
type Data = { image: Raster; direction: Direction; energy: Float64Array; dist: Float64Array; parent: Int32Array; visited: Uint8Array; traced: Uint8Array; batch: LearningBatch | null };
type Reply = { action: "ready" | "batch" | "error"; batch?: LearningBatch; error?: string };
const fmt = (n: number) => Number.isNaN(n) ? "—" : Number.isFinite(n) ? n.toFixed(1) : "∞";
const ww = 6, wh = 5;

export default function ImageLearningLab({ image, direction, canEdit, focus, onViewportChange, onToggleMask, onShowSeam, onLiveEvent, runRequest, stopRequest, externalActive, externalPaused, workflowStage = "computing", onRunError, onBusyChange }: Props) {
  const worker = useRef<Worker | null>(null), data = useRef<Data | null>(null), pending = useRef(false);
  const codeView = useRef<HTMLPreElement | null>(null);
  const lastStartedRequest = useRef(0), published = useRef<Data | null>(null);
  const [revision, setRevision] = useState(0), [ready, setReady] = useState(false), [error, setError] = useState("");
  const [running, setRunning] = useState(false), [speed, setSpeed] = useState(0);
  const [seekDecision, setSeekDecision] = useState(false);
  const observationIndex = useRef(0);
  const [ox, setOx] = useState(0), [oy, setOy] = useState(0), [restart, setRestart] = useState(0);
  useEffect(() => { onBusyChange?.(!!image && !error && (!ready || running || seekDecision)); }, [image, error, ready, running, seekDecision, onBusyChange]);
  useEffect(() => {
    worker.current?.terminate(); worker.current = null; data.current = null; pending.current = false; published.current = null;
    setReady(false); setRunning(false); setSeekDecision(false); setError("");
    if (!image) return;
    const fresh: Data = { image, direction, energy: new Float64Array(image.width * image.height).fill(NaN), dist: new Float64Array(image.width * image.height).fill(NaN), parent: new Int32Array(image.width * image.height).fill(-1), visited: new Uint8Array(image.width * image.height), traced: new Uint8Array(image.width * image.height), batch: null };
    data.current = fresh;
    const timer = window.setTimeout(() => {
      const instance = new Worker(new URL("./lessonWorker.ts", import.meta.url), { type: "module" });
      worker.current = instance;
      instance.onmessage = (message: MessageEvent<Reply>) => {
        if (message.data.action === "error") { pending.current = false; setRunning(false); setSeekDecision(false); setError(message.data.error || "Lỗi tính toán."); onRunError(message.data.error || "Lỗi tính toán."); return; }
        if (message.data.action === "ready") {
          const input=message.data.batch;
          if(data.current!==fresh)return;
          if(input){for(const item of input.energyUpdates)fresh.energy[item.index]=item.value;fresh.batch=input;onLiveEvent?.(image,null,input);}
          setReady(true);setRevision(v=>v+1);return;
        }
        const batch = message.data.batch;
        if (!batch || data.current !== fresh) return;
        for (const item of batch.energyUpdates) fresh.energy[item.index] = item.value;
        for (const item of batch.dpUpdates) { fresh.dist[item.index] = item.value; fresh.parent[item.index] = item.parent; fresh.visited[item.index] = 1; }
        for (const point of batch.traceUpdates) fresh.traced[point.y * image.width + point.x] = 1;
        fresh.batch = batch; pending.current = false; onLiveEvent?.(image, batch.lastEvent, batch);
        if (batch.phase === "done" || batch.phase === "blocked") { setRunning(false); setSeekDecision(false); }
        setRevision(v => v + 1);
      };
      instance.onerror = () => { pending.current = false; setRunning(false); setSeekDecision(false); setError("Web Worker không thể khởi chạy."); onRunError("Web Worker không thể khởi chạy."); };
      instance.postMessage({ action: "start", image, direction });
    }, 100);
    return () => { window.clearTimeout(timer); instanceCleanup(); };
    function instanceCleanup() { worker.current?.terminate(); worker.current = null; pending.current = false; onLiveEvent?.(null, null, null); }
  }, [image, direction, restart, stopRequest, onLiveEvent, onRunError]);
  const advance = useCallback((count: number) => {
    if (!worker.current || pending.current || !ready) return;
    pending.current = true; worker.current.postMessage({ action: "advance", count,byLine:speed===0&&!seekDecision });
  }, [ready,speed,seekDecision]);
  const current = data.current?.image === image && data.current.direction === direction ? data.current : null;
  const batch = current?.batch, phase: LivePhase = batch?.phase ?? "energy";
  const total = image ? image.width * image.height : 0;
  useEffect(() => {
    if (!externalActive || !ready || !runRequest || runRequest === lastStartedRequest.current) return;
    if (phase === "done" || phase === "blocked") { setRestart(v => v + 1); return; }
    lastStartedRequest.current = runRequest;
    setSeekDecision(false);setSpeed(4096); setRunning(true);
  }, [ready, runRequest, phase, externalActive]);
  useEffect(() => {
    if (!ready || externalPaused || (!running && !seekDecision) || phase === "done" || phase === "blocked") return;
    if (seekDecision && ((batch?.dpDone ?? 0) >= observationIndex.current || phase === "choose" || phase === "trace")) { setSeekDecision(false); return; }
    const count = seekDecision ? phase === "energy" ? 4096 : Math.min(4096, Math.max(1, observationIndex.current - (batch?.dpDone ?? 0))) : phase === "trace" ? Math.min(speed, 16) : speed;
    const delay = speed===0&&!seekDecision?220:phase === "choose" ? 240 : speed === 1 && !seekDecision ? 280 : phase === "trace" ? 40 : 32;
    const timer = window.setTimeout(() => advance(count), delay);
    return () => window.clearTimeout(timer);
  }, [ready, running, seekDecision, speed, phase, revision, advance, batch, total, externalPaused, image, direction]);
  const width = image?.width ?? 0, height = image?.height ?? 0, cols = Math.min(ww, width), rows = Math.min(wh, height);
  const x0 = Math.min(ox, Math.max(0, width - cols)), y0 = Math.min(oy, Math.max(0, height - rows));
  useEffect(() => {
    if (!focus || focus.image !== image || !width || !height) return;
    const next = focusWindowOrigin(focus.x, focus.y, width, height, cols, rows); setOx(next.x); setOy(next.y);
  }, [focus, image, width, height, cols, rows]);
  useEffect(() => { if (image) onViewportChange({ image, direction, x: x0, y: y0, width: cols, height: rows }); }, [image, direction, x0, y0, cols, rows, onViewportChange]);
  const live = batch?.lastEvent ?? null;
  useEffect(() => {
    if (!live || live.x < 0 || live.y < 0 || !width || !height) return;
    if (live.x < x0 || live.x >= x0 + cols || live.y < y0 || live.y >= y0 + rows) {
      const next = focusWindowOrigin(live.x, live.y, width, height, cols, rows); setOx(next.x); setOy(next.y);
    }
  // Follow a new algorithm event; manual panning while paused must stay put.
  }, [live, width, height, cols, rows]);
  const cells: { x: number; y: number; index: number; rgb: number[]; protected: boolean }[] = [];
  if (image) for (let y = y0; y < y0 + rows; y++) for (let x = x0; x < x0 + cols; x++) {
    const index = y * width + x; cells.push({ x, y, index, rgb: Array.from(image.data.slice(index * 4, index * 4 + 3)), protected: !!image.mask[index] });
  }
  const active = live && live.x >= 0 && live.y >= 0 ? live.y * width + live.x : -1;
  const rgbAt = (x: number, y: number) => image ? Array.from(image.data.slice(4 * (y * width + x), 4 * (y * width + x) + 3)).join(",") : "";
  const status = !image ? "Chọn ảnh để xem thuật toán chạy trên từng pixel thật."
    : error || !ready ? error || "Đang khởi tạo lần tính mới từ ảnh và mask hiện tại…"
    : !live ? "E đã được chuẩn bị từ ảnh. Bấm Bước tiếp để chạy ô DP đầu tiên; D và parent chưa được tính."
    : live.kind === "energy" ? `Pixel (${live.x},${live.y}): trái RGB(${rgbAt(live.neighbors![0].x,live.neighbors![0].y)}), phải RGB(${rgbAt(live.neighbors![1].x,live.neighbors![1].y)}), trên RGB(${rgbAt(live.neighbors![2].x,live.neighbors![2].y)}), dưới RGB(${rgbAt(live.neighbors![3].x,live.neighbors![3].y)}). Δx² = ${live.dx2}, Δy² = ${live.dy2}; E = √(Δx² + Δy²) = ${fmt(live.value)}.`
    : live.kind === "init" ? `Biên bắt đầu tại (${live.x},${live.y}): ${image.mask[active] ? "mask bảo vệ nên D = ∞" : `D = E = ${fmt(live.value)}`}.`
    : live.kind === "cell" ? `Pixel (${live.x},${live.y}): ${image.mask[active] ? "mask chặn đường đi; D = ∞" : `E = ${fmt(current!.energy[active])}; ${live.candidates.map(c => `D(${c.x},${c.y}) = ${fmt(c.value)}`).join("; ")}; chọn ${live.chosen ? `(${live.chosen.x},${live.chosen.y})` : "không có tiền nhiệm hợp lệ"}; D = ${fmt(live.value)}`}.`
    : live.kind === "end" ? live.x < 0 ? "Không có điểm cuối khả thi: mask chặn mọi seam." : `Chọn điểm cuối (${live.x},${live.y}) với tổng năng lượng nhỏ nhất ${fmt(live.value)}.`
    : `Truy vết pixel (${live.x},${live.y}) theo parent đã lưu. ${phase === "done" ? "Đã hoàn thành seam." : ""}`;
  function showSeam() {
    if (!image || !current || !batch || batch.phase !== "done" || batch.cost === null) return;
    const seam = Array(direction === "vertical" ? height : width).fill(-1);
    for (let i = 0; i < current.traced.length; i++) if (current.traced[i]) {
      const x = i % width, y = Math.floor(i / width);
      seam[direction === "vertical" ? y : x] = direction === "vertical" ? x : y;
    }
    onShowSeam(image, direction, seam, batch.cost, new Float64Array(current.energy));
  }
  useEffect(() => {
    if (!current || !batch || batch.phase !== "done" || batch.cost === null || published.current === current) return;
    published.current = current;
    showSeam();
  }, [current, batch, image, direction, onShowSeam]);
  const codeLines = sourceTrace(live, active >= 0 && !!image?.mask[active], workflowStage, direction, "init");
  const activeCodeKey = codeLines.filter(line => line.active).map(line => line.number).join(",");
  useEffect(() => {
    const view = codeView.current, line = view?.querySelector<HTMLElement>(".lit");
    if (!view) return;
    if (!line) { view.scrollTop = 0; return; }
    view.scrollTop += line.getBoundingClientRect().top - view.getBoundingClientRect().top - view.clientHeight / 2 + line.clientHeight / 2;
  }, [activeCodeKey, workflowStage]);
  const displayedKind = live?.kind;
  const isDpEvent = !!live && ["init", "cell", "end", "trace"].includes(live.kind);
  const observationPoint = focus?.image === image ? {x:focus.x,y:focus.y} : {x:Math.floor(width/2),y:Math.floor(height/2)};
  const targetIndex = direction === "vertical" ? observationPoint.y*width+observationPoint.x : observationPoint.x*height+observationPoint.y;
  const canSeekDecision = ready && !externalActive && !running && !seekDecision && (phase === "energy" || phase === "dp") && (batch?.dpDone ?? 0) <= targetIndex;
  const stepTitle = workflowStage === "removed" ? "Vừa xóa seam → tạo ảnh và mask mới"
    : workflowStage === "seam" ? "Giữ seam đã tìm được trên ảnh"
    : workflowStage === "complete" ? "Đã hoàn tất lượt chạy"
    : workflowStage === "blocked" ? "Không có seam hợp lệ"
    : displayedKind === "energy" ? "Chuẩn bị đầu vào: tính E từ RGB"
    : displayedKind === "init" || displayedKind === "cell" ? "DP: tính chi phí tối ưu đến pixel"
    : displayedKind === "end" ? "DP: chọn điểm cuối có D nhỏ nhất"
    : displayedKind === "trace" ? "DP: khôi phục seam từ parent" : "Chưa thực hiện bước tính";
  return <section className="learning panel image-learning" id="algorithm">
    <div className="section-head"><div><span className="eyebrow">QUY HOẠCH ĐỘNG</span><h2>Diễn biến thuật toán</h2></div><span className="lesson-phase">{workflowStage==="removed"?"Xóa seam":phase==="dp"?"Điền bảng D":phase==="choose"?"Chọn điểm cuối":phase==="trace"?"Truy vết":phase==="done"?"Hoàn tất":phase==="blocked"?"Bị chặn":"Chuẩn bị"}</span></div>
    <div className="algorithm-progress" aria-label="Tiến độ DP"><span>E <b>{batch?.energyDone ?? 0}/{total}</b></span><span className={isDpEvent?"progress-current":""}>D <b>{batch?.dpDone ?? 0}/{total}</b></span><span>Truy vết <b>{batch?.traceDone ?? 0} px</b></span></div>
    <ol className="workflow-ribbon" aria-label="Quy trình thực tế">{["E từ RGB","DP: D, parent","Chọn điểm cuối","Truy vết","Xóa seam"].map((label,index)=><li key={label} aria-current={index===(workflowStage==="removed"?4:!live?0:live.kind==="init"||live.kind==="cell"?1:live.kind==="end"?2:live.kind==="trace"?3:0)?"step":undefined}>{label}</li>)}</ol>
    <p className="observation-hint">Chọn pixel trên ảnh, rồi chạy tới ({observationPoint.x}, {observationPoint.y}) để xem DP quyết định.</p>
    <div className="lesson-controls">
      <div className="control-row"><button onClick={() => {observationIndex.current=targetIndex;setSpeed(0);setSeekDecision(true);}} disabled={!canSeekDecision}>{seekDecision ? "Đang tính tới điểm quan sát…" : "Xem DP chọn đường trên ảnh"}</button><button onClick={() => advance(1)} disabled={externalActive || !ready || running || seekDecision || phase === "done" || phase === "blocked"}>Bước tiếp</button><button onClick={() => setRunning(v => !v)} disabled={externalActive || !ready || seekDecision || phase === "done" || phase === "blocked"}>{running ? "Tạm dừng lượt này" : "Chạy lượt này"}</button><button className="ghost" onClick={() => setRestart(v => v+1)} disabled={!image || !canEdit}>Làm lại</button></div>
      <label className="field-label">Cách chạy <select value={speed} onChange={e => setSpeed(Number(e.target.value))}><option value={0}>Từng dòng lệnh</option><option value={1}>1 pixel / nhịp</option><option value={32}>32 pixel / nhịp</option><option value={512}>512 pixel / nhịp</option><option value={4096}>4096 pixel / nhịp</option></select></label>
    </div>
        <div className="execution-panel">
        <div className="source-head"><strong>Mã của bước vừa thực hiện · src/core.ts:{activeCodeKey || "\u2014"}</strong><span>{workflowStage === "seam" || workflowStage === "complete" ? "Đang giữ kết quả · không thực thi" : externalPaused ? "Tạm dừng tại bước này" : live || workflowStage === "removed" ? "Dòng thao tác vừa hoàn tất" : "Chưa chạy · không tô sáng"}</span></div>
        <pre ref={codeView} className="source-code" aria-label="Đoạn mã nguồn thuật toán hiện tại">{codeLines.map(line => <span key={line.number} className={line.active ? "lit" : ""}><b>{line.number}</b>{line.code}{"\n"}</span>)}</pre>
        <p className="fineprint">{speed===0?"Theo dòng: thuật toán dừng sau mỗi thao tác; khung mã tự theo dòng vừa chạy.":"Chạy nhanh: một nhịp xử lý nhiều thao tác; khung mã hiển thị bước cuối của nhịp."}</p></div>

    <div className="learning-layout"><div>
      <div className="learning-nav">
        <label>Cột bắt đầu <input aria-label="Cột bắt đầu" type="number" min="0" max={Math.max(0,width-cols)} value={x0} disabled={!image} onChange={e => setOx(Math.max(0,Math.min(width-cols,Number(e.target.value)||0)))} /></label>
        <label>Hàng bắt đầu <input aria-label="Hàng bắt đầu" type="number" min="0" max={Math.max(0,height-rows)} value={y0} disabled={!image} onChange={e => setOy(Math.max(0,Math.min(height-rows,Number(e.target.value)||0)))} /></label>
        <span>{direction === "vertical" ? "DP quét từ trên xuống" : "DP quét từ trái sang phải"}; lưới giữ tọa độ ảnh gốc.</span>
      </div>
      {current ? <>
        <div className="pixel-preview-head"><strong>Pixel RGB thật · vùng ({x0},{y0})</strong><span>Vàng: đang tính · xanh: tham chiếu · hồng: mask</span></div>
        <div className="pixel-preview" aria-label="Pixel RGB ảnh hiện tại" style={{gridTemplateColumns:`repeat(${cols},1fr)`}}>
          {cells.map(c => <div key={`rgb-${c.index}`} className={`pixel-preview-cell ${c.index === active ? "live-active" : ""} ${live?.neighbors?.some(p => p.x === c.x && p.y === c.y) || live?.candidates.some(p => p.x === c.x && p.y === c.y) ? "live-neighbor" : ""}`} style={{backgroundColor:`rgb(${c.rgb.join(",")})`}} title={`(${c.x},${c.y}) · RGB ${c.rgb.join(",")}`}>
            {c.protected && <span className="pixel-mask-marker">●</span>}{current.traced[c.index] === 1 && <span className="pixel-seam-marker" />}
          </div>)}
        </div>
        <div className="dp-grid-title"><strong>Bảng D của DP</strong><span>D: chi phí cả đường đi / E: năng lượng pixel / mũi tên: parent</span></div>
        <p className="grid-scope">DP tính trên toàn ảnh {width} × {height}. Đang xem {cols} × {rows} pixel.</p>
        <div className="grid" role="grid" aria-label="Năng lượng và quy hoạch động đang tính trên ảnh" style={{gridTemplateColumns:`repeat(${cols},1fr)`}}>
          {cells.map(c => <button key={c.index} role="gridcell" disabled={!canEdit} onClick={() => onToggleMask(c.x,c.y)} className={`grid-cell image-cell ${c.protected ? "protected" : ""} ${c.index === active ? "selected" : ""} ${live?.candidates.some(p => p.x === c.x && p.y === c.y) ? "predecessor" : ""} ${live?.chosen?.x === c.x && live.chosen.y === c.y ? "chosen" : ""} ${current.traced[c.index] ? "traced" : ""}`} title={`(${c.x},${c.y}) · RGB ${c.rgb.join(",")} · E ${fmt(current.energy[c.index])} · D ${current.visited[c.index] ? fmt(current.dist[c.index]) : "—"}`}>
            <span className="pixel-swatch" style={{backgroundColor:`rgb(${c.rgb.join(",")})`}}/><strong>D {current.visited[c.index] ? fmt(current.dist[c.index]) : "—"}</strong><small>E {fmt(current.energy[c.index])}</small>{current.parent[c.index] >= 0 && <b className="parent-arrow" aria-label="Tiền nhiệm đã chọn">{direction === "vertical" ? (["↖","↑","↗"] as const)[Math.sign(current.parent[c.index] - c.x) + 1] : (["↖","←","↙"] as const)[Math.sign(current.parent[c.index] - c.y) + 1]}</b>}{c.protected && <b className="cell-lock">CẤM</b>}
          </button>)}
        </div>
      </> : <div className="learning-empty">{status}</div>}
      <div className="legend"><span><i className="legend-dot pink"/> Pixel bảo vệ</span><span><i className="legend-dot blue"/> Pixel tham chiếu</span><span><i className="legend-dot yellow"/> Đang xử lý / seam</span></div>
      <p className="fineprint">D là chi phí cả đường đi; E là năng lượng pixel. Bấm ô để bật/tắt bảo vệ.</p>
    </div><div className="learning-side">
      <div className="explanation">
        <h3>{stepTitle}</h3>
        <div className="dp-step-details" tabIndex={0} aria-label="Chi tiết bước DP và truy vết">
        {live && (live.kind === "init" || live.kind === "cell") && <DecisionStep event={live} energy={current?.energy[active] ?? NaN} protectedPixel={!!image?.mask[active]} direction={direction} />}
        {live?.execution&&<details className="instruction-locals"><summary>Biến trong lõi {direction==="horizontal"?"· tọa độ ảnh chuyển vị":""}</summary><p className="fineprint">Ảnh, bảng D và tiền nhiệm phía trên dùng tọa độ ảnh gốc. Biến x, y bên dưới thuộc lõi đang chạy.</p><div className="instruction-values">{Object.entries(live.execution.locals).map(([key,value])=><div key={key}><span>{key}</span><b>{Number.isInteger(value)?value:fmt(value)}</b></div>)}</div></details>}
        {(!live?.execution || live.execution.complete) && live?.kind !== "init" && live?.kind !== "cell" && <p role="status">{workflowStage === "removed" ? "Đã chép các pixel còn lại và mask sang ảnh mới, bỏ đúng seam vừa hiển thị. Lượt kế tiếp bắt đầu tính E lại từ pixel (0,0)." : workflowStage === "seam" ? "Truy vết đã hoàn tất. Đang hiển thị đường seam trước khi thực hiện bước tiếp theo." : workflowStage === "complete" ? "Lượt chạy đã kết thúc; không có dòng thuật toán đang chạy." : status}</p>}
        {live && live.x >= 0 && <div className="runtime-values" aria-label="Giá trị thực tại bước hiện tại">
          <div className="runtime-kv"><span>Pixel</span><strong>({live.x}, {live.y})</strong><span>RGB</span><strong>{rgbAt(live.x, live.y)}</strong><span>Mask</span><strong>{image?.mask[active] ? "Cấm đi qua" : "Cho phép"}</strong></div>
          {live.kind === "energy" && <div className="runtime-math"><span>Δx² = {live.dx2}</span><span>Δy² = {live.dy2}</span><strong>E = √({live.dx2} + {live.dy2}) = {fmt(live.value)}</strong></div>}
          {(!live.execution || live.execution.complete) && (live.kind === "end" || live.kind === "trace") && <div className="runtime-math"><strong>Kết quả DP: tổng năng lượng seam tối thiểu {fmt(batch?.cost ?? NaN)}</strong>{live.kind === "trace" && <span>{current && current.parent[active] >= 0 ? `parent → ${direction === "vertical" ? `(${current.parent[active]},${live.y - 1})` : `(${live.x - 1},${current.parent[active]})`}` : "Đã tới biên bắt đầu của đường đi."}</span>}</div>}
        </div>}
        </div>
        <p className="fineprint">Dữ liệu và dòng mã lấy từ cùng một lần chạy trên ảnh hiện tại.</p>
      </div>
    </div></div>
  </section>;
}

