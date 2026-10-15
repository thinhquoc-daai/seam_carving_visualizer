import {
  useCallback,
  memo,
  useEffect,
  useRef,
  useState,
  type PointerEvent as ReactPointerEvent,
} from "react";
import { removeSeam, type Direction, type Raster } from "./core";
import Comparison from "./Comparison";
import ProtectionDemo, { type ProtectionMode } from "./ProtectionDemo";
import { canvasPixel, fitScale, viewportDisplayRect } from "./geometry";
import ImageLearningLab, {
  type LessonFocus,
  type LessonViewport,
} from "./ImageLearningLab";
import type { LearningBatch, LiveEvent, LivePhase } from "./learningSession";

type View = { image: boolean; energy: boolean; mask: boolean; seam: boolean };
type Preview = { seam: number[]; cost: number; energy: Float64Array } | null;
type Workflow = {mode:"preview"|"one"|"target";phase:"computing"|"seam"|"removed"|"complete"|"blocked";paused:boolean;goal:number;total:number;completed:number};
type RemovalRecord = {before:string;after:string;cost:number;energyPixels:number;dpPixels:number};
type LiveState = {
  image: Raster;
  energy:Float64Array;
  event: LiveEvent | null;
  phase: LivePhase;
  energyDone: number;
  dpDone: number;
  traced: { x: number; y: number }[];
};
const samples = [
  {
    name: "Bờ biển yên",
    file: "/samples/coast.svg",
    note: "Vùng trời và biển khá đều: seam thường len qua nền.",
  },
  {
    name: "Những ngọn đồi",
    file: "/samples/hills.svg",
    note: "Quan sát đường đi tối ưu qua các vùng năng lượng khác nhau.",
  },
  {
    name: "Lưới hình học",
    file: "/samples/geometry.svg",
    note: "Quan sát chi phí DP qua vùng có đường thẳng và họa tiết.",
  },
];
function formatCost(value: number) {
  return Number.isFinite(value) ? value.toFixed(1) : "Không khả thi";
}

const ImagePanel = memo(function ImagePanel({
  image,
  energy,
  preview,
  direction,
  view,
  brush,
  eraser,
  zoom,
  inspecting,
  viewport,
  live,
  onMaskCommit,
  onInspect,
  disabled,
}: {
  image: Raster | null;
  energy:Float64Array|null;
  preview: Preview;
  direction: Direction;
  view: View;
  brush: number;
  eraser: boolean;
  zoom: number;
  inspecting: boolean;
  viewport: LessonViewport | null;
  live: LiveState | null;
  onMaskCommit: (image: Raster, mask: Uint8Array) => void;
  onInspect: (x: number, y: number) => void;
  disabled: boolean;
}) {
  const ref = useRef<HTMLCanvasElement>(null),
    progressRef = useRef<HTMLCanvasElement>(null),
    maskRef = useRef<HTMLCanvasElement>(null),
    frameRef = useRef<HTMLDivElement>(null),
    painting = useRef(false),
    lastPoint = useRef<{ x: number; y: number } | null>(null);
  const stroke = useRef<{image:Raster;mask:Uint8Array;changed:boolean;brush:number;eraser:boolean}|null>(null);
  const [frameSize, setFrameSize] = useState({ width: 0, height: 0 });
  useEffect(() => {
    const frame = frameRef.current;
    if (!frame) return;
    const observer = new ResizeObserver(() =>
      setFrameSize({ width: frame.clientWidth, height: frame.clientHeight }),
    );
    observer.observe(frame);
    return () => observer.disconnect();
  }, []);
  useEffect(() => {
    const canvas = ref.current;
    if (!canvas || !image) return;
    canvas.width = image.width;
    canvas.height = image.height;
    const ctx = canvas.getContext("2d")!;
    if (view.image)
      ctx.putImageData(
        new ImageData(
          new Uint8ClampedArray(image.data),
          image.width,
          image.height,
        ),
        0,
        0,
      );
    else {
      ctx.fillStyle = "#12212c";
      ctx.fillRect(0, 0, image.width, image.height);
    }
    const energyValues=energy??preview?.energy;
    if (view.energy && energyValues) {
      const pixels = ctx.getImageData(0, 0, image.width, image.height),
        arr = pixels.data;
      let max = 0;
      for (const e of energyValues) if(Number.isFinite(e))max = Math.max(max, e);
      for (let i = 0; i < energyValues.length; i++) {
        const v = Number.isFinite(energyValues[i])?Math.round(255 * Math.sqrt(energyValues[i] / (max || 1))):0;
        if (view.image) {
          arr[i * 4] = Math.round(arr[i * 4] * 0.48 + v * 0.52);
          arr[i * 4 + 1] = Math.round(arr[i * 4 + 1] * 0.48 + v * 0.52);
          arr[i * 4 + 2] = Math.round(arr[i * 4 + 2] * 0.48 + v * 0.52);
        } else {
          arr[i * 4] = v;
          arr[i * 4 + 1] = v;
          arr[i * 4 + 2] = v;
          arr[i * 4 + 3] = 255;
        }
      }
      ctx.putImageData(pixels, 0, 0);
    }
    if (view.seam && preview) {
      ctx.fillStyle = "#ffd55c";
      for (let i = 0; i < preview.seam.length; i++) {
        const x = direction === "vertical" ? preview.seam[i] : i,
          y = direction === "vertical" ? i : preview.seam[i];
        ctx.fillRect(x, y, 1, 1);
      }
    }
  }, [image, preview, direction, view, energy]);
  useEffect(() => {
    painting.current=false;stroke.current=null;lastPoint.current=null;
    const canvas=maskRef.current;if(!canvas||!image)return;
    canvas.width=image.width;canvas.height=image.height;
    const ctx=canvas.getContext("2d")!;
    ctx.fillStyle="rgba(245,74,119,.65)";
    for(let i=0;i<image.mask.length;i++)if(image.mask[i])ctx.fillRect(i%image.width,Math.floor(i/image.width),1,1);
  },[image]);
  useEffect(() => {
    const overlay = progressRef.current;
    if (!overlay || !image) return;
    overlay.width = image.width;
    overlay.height = image.height;
    const ctx = overlay.getContext("2d")!;
    if (!live || live.image !== image) return;
    if (live.phase === "energy") {
      ctx.fillStyle = "rgba(66, 226, 220, .24)";
      const rows = Math.floor(live.energyDone / image.width);
      ctx.fillRect(0, 0, image.width, rows);
      ctx.fillRect(0, rows, live.energyDone % image.width, 1);
    } else if (live.phase === "dp" || live.phase === "choose") {
      ctx.fillStyle = "rgba(184, 233, 71, .29)";
      if (direction === "vertical") {
        const rows = Math.floor(live.dpDone / image.width);
        ctx.fillRect(0, 0, image.width, rows);
        ctx.fillRect(0, rows, live.dpDone % image.width, 1);
      } else {
        const columns = Math.floor(live.dpDone / image.height);
        ctx.fillRect(0, 0, columns, image.height);
        ctx.fillRect(columns, 0, 1, live.dpDone % image.height);
      }
    }
    // Show the optimal prefixes that DP actually stored at the predecessors.
    const decision=live.event;
    if(decision?.kind === "cell" || decision?.kind === "init") {
      ctx.setLineDash([]);
      const drawPath = (path: {x:number;y:number}[], color:string, lineWidth:number) => {
        if(!path.length)return;
        ctx.strokeStyle=color;ctx.lineWidth=lineWidth;ctx.beginPath();
        path.forEach((point,index)=>index?ctx.lineTo(point.x+.5,point.y+.5):ctx.moveTo(point.x+.5,point.y+.5));
        ctx.stroke();
      };
      for(const candidate of decision.candidates)drawPath(candidate.path??[],"rgba(95,184,238,.85)",2);
      drawPath(decision.optimalPath?.length?decision.optimalPath:decision.decision?.proposedPath??[],"#ffd55c",3);
    }
    ctx.fillStyle = "#ffd55c";
    for (const point of live.traced) ctx.fillRect(point.x, point.y, 1, 1);
    if (live.phase !== "done" && live.phase !== "blocked" && live.event && live.event.x >= 0 && live.event.y >= 0) {
      ctx.strokeStyle = "rgba(124,199,255,.85)";
      ctx.lineWidth = 1;
      ctx.setLineDash([5, 4]);
      ctx.beginPath();
      ctx.moveTo(live.event.x + .5, 0);
      ctx.lineTo(live.event.x + .5, image.height);
      ctx.moveTo(0, live.event.y + .5);
      ctx.lineTo(image.width, live.event.y + .5);
      ctx.stroke();
    }
  }, [image, live, direction]);
  function paint(event: ReactPointerEvent<HTMLCanvasElement>) {
    const draft=stroke.current;
    if (disabled || !painting.current || !image || !draft || draft.image!==image) return;
    const point = canvasPixel(
      event.clientX,
      event.clientY,
      event.currentTarget.getBoundingClientRect(),
      image.width,
      image.height,
    );
    const last = lastPoint.current;
    const count = last
      ? Math.max(Math.abs(point.x - last.x), Math.abs(point.y - last.y))
      : 0;
    const points: { x: number; y: number }[] = [];
    for (let i = last ? 1 : 0; i <= count; i++) {
      const t = count ? i / count : 0;
      points.push({
        x: last ? Math.round(last.x + (point.x - last.x) * t) : point.x,
        y: last ? Math.round(last.y + (point.y - last.y) * t) : point.y,
      });
    }
    const ctx=maskRef.current?.getContext("2d"),radius=Math.max(.5,draft.brush/2),value=draft.eraser?0:1;
    if(ctx)ctx.fillStyle="rgba(245,74,119,.65)";
    for(const {x,y} of points)
      for(let yy=Math.max(0,Math.floor(y-radius));yy<=Math.min(image.height-1,Math.ceil(y+radius));yy++)
        for(let xx=Math.max(0,Math.floor(x-radius));xx<=Math.min(image.width-1,Math.ceil(x+radius));xx++){
          const index=yy*image.width+xx;
          if((xx-x)**2+(yy-y)**2>radius**2||draft.mask[index]===value)continue;
          draft.mask[index]=value;draft.changed=true;
          ctx?.clearRect(xx,yy,1,1);if(value)ctx?.fillRect(xx,yy,1,1);
        }
    lastPoint.current = point;
  }
  function finishStroke(){
    const draft=stroke.current;
    painting.current=false;stroke.current=null;lastPoint.current=null;
    if(draft?.changed&&draft.image===image)onMaskCommit(draft.image,draft.mask);
  }
  function inspect(event: ReactPointerEvent<HTMLCanvasElement>) {
    if (disabled || !image) return;
    const point = canvasPixel(
      event.clientX,
      event.clientY,
      event.currentTarget.getBoundingClientRect(),
      image.width,
      image.height,
    );
    onInspect(point.x, point.y);
  }
  const scale =
    image && frameSize.width && frameSize.height
      ? fitScale(frameSize.width, frameSize.height, image.width, image.height) *
        zoom
      : 1;
  const displayWidth = image ? Math.max(1, Math.round(image.width * scale)) : 0;
  const displayHeight = image
    ? Math.max(1, Math.round(image.height * scale))
    : 0;
  const roi = viewport?.image === image ? viewport : null;
  const roiStyle =
    roi && image
      ? viewportDisplayRect(
          roi.x,
          roi.y,
          roi.width,
          roi.height,
          image.width,
          image.height,
          displayWidth,
          displayHeight,
        )
      : undefined;
  const active = live?.image === image && live.phase !== "done" && live.phase !== "blocked" ? live.event : null;
  const activeStyle = active && active.x >= 0 && active.y >= 0 && image
    ? viewportDisplayRect(active.x, active.y, 1, 1, image.width, image.height, displayWidth, displayHeight)
    : undefined;
  return (
    <div className="image-frame" ref={frameRef}>
      {image ? (
        <div
          className="canvas-stage"
          style={{ width: displayWidth, height: displayHeight }}
        >
          <canvas
            ref={ref}
            style={{
              width: displayWidth,
              height: displayHeight,
              imageRendering: inspecting || zoom > 1 ? "pixelated" : "auto",
            }}
            aria-label={`Ảnh đang xử lý ${image.width} × ${image.height}`}
            className={disabled ? "" : inspecting ? "inspectable" : "paintable"}
            onPointerDown={(e) => {
              if (disabled || !e.isPrimary || e.button!==0) return;
              if (inspecting) {
                inspect(e);
                return;
              }
              painting.current = true;
              stroke.current={image:image!,mask:new Uint8Array(image!.mask),changed:false,brush,eraser};
              lastPoint.current = null;
              e.currentTarget.setPointerCapture(e.pointerId);
              paint(e);
            }}
            onPointerMove={paint}
            onPointerUp={e=>{paint(e);finishStroke();}}
            onPointerCancel={finishStroke}
            onLostPointerCapture={finishStroke}
          />
          <canvas ref={maskRef} className="mask-overlay" aria-hidden="true" style={{width:displayWidth,height:displayHeight,visibility:view.mask?"visible":"hidden"}}/>
          <canvas ref={progressRef} className="algorithm-progress-overlay" aria-hidden="true" style={{ width: displayWidth, height: displayHeight }} />
          {roiStyle && (
            <div
              className="viewport-outline"
              aria-hidden="true"
              style={roiStyle}
            />
          )}
          {activeStyle && <div className="live-pixel-outline" aria-hidden="true" style={activeStyle} />}
        </div>
      ) : (
        <div className="empty-art">
          <strong>Chọn ảnh để quan sát DP</strong>
          <span>Chọn ảnh mẫu hoặc thả ảnh PNG/JPEG vào đây.</span>
        </div>
      )}
      {image && (
        <span className="image-badge">
          {inspecting && !disabled
            ? "Chạm để xem pixel trong bảng DP"
            : brush > 0 && !disabled
              ? "Kéo để tô vùng bảo vệ"
              : "Ảnh đang xử lý"}{" "}
          · {image.width} × {image.height} · {Math.round(zoom * 100)}% khung
        </span>
      )}
    </div>
  );
});

export default function App() {
  const [image,setImage]=useState<Raster|null>(null), [name,setName]=useState("");
  const [direction,setDirection]=useState<Direction>("vertical");
  const [brush,setBrush]=useState(4), [zoom,setZoom]=useState(1);
  const [inspectMode,setInspectMode]=useState(true), [eraser,setEraser]=useState(false);
  const [focus,setFocus]=useState<LessonFocus|null>(null), [viewport,setViewport]=useState<LessonViewport|null>(null);
  const [live,setLive]=useState<LiveState|null>(null), [preview,setPreview]=useState<Preview>(null);
  const [busy,setBusy]=useState(false), [loading,setLoading]=useState(false);
  const [error,setError]=useState(""), [notice,setNotice]=useState("");
  const [original,setOriginal]=useState<Raster|null>(null), [target,setTarget]=useState(1);
  const [view,setView]=useState<View>({image:true,energy:false,mask:true,seam:true});
  const [workflow,setWorkflow]=useState<Workflow|null>(null),[history,setHistory]=useState<RemovalRecord[]>([]);
  const [runRequest,setRunRequest]=useState(0),[stopRequest,setStopRequest]=useState(0);
  const [protectionSource,setProtectionSource]=useState<Raster|null>(null);
  const workflowRef=useRef<Workflow|null>(null);
  const updateWorkflow=useCallback((next:Workflow|null)=>{workflowRef.current=next;setWorkflow(next);},[]);
  const stopWorkflow=useCallback(()=>{generation.current++;updateWorkflow(null);setStopRequest(v=>v+1);},[updateWorkflow]);
  const currentRef=useRef<Raster|null>(null), directionRef=useRef<Direction>("vertical"), generation=useRef(0), fileInput=useRef<HTMLInputElement>(null);
  const active=!!workflow&&["computing","seam","removed"].includes(workflow.phase);
  const locked=busy||loading||active;
  const updateViewport=useCallback((next:LessonViewport)=>setViewport(next),[]);
  const updateBusy=useCallback((next:boolean)=>setBusy(next),[]);
  const reportRunError=useCallback((message:string)=>{setError(message);updateWorkflow(null);},[updateWorkflow]);
  const updateLive=useCallback((raster:Raster|null,event:LiveEvent|null,batch:LearningBatch|null)=>{
    if(raster&&raster!==currentRef.current)return;
    if(batch?.phase==="dp")setPreview(null);
    if(batch?.phase==="blocked"){setPreview(null);const flow=workflowRef.current;if(flow?.phase==="computing")updateWorkflow({...flow,phase:"blocked"});}
    setLive(previous=>{
      if(!raster||!batch)return null;
      const energy=previous?.image===raster?previous.energy:new Float64Array(raster.width*raster.height).fill(NaN);
      for(const update of batch.energyUpdates)energy[update.index]=update.value;
      return {image:raster,energy,event,phase:batch.phase,energyDone:batch.energyDone,dpDone:batch.dpDone,traced:[...(previous?.image===raster?previous.traced:[]),...batch.traceUpdates]};
    });
  },[updateWorkflow]);
  const showSeam=useCallback((raster:Raster,dir:Direction,seam:number[],cost:number,energy:Float64Array)=>{
    if(raster!==currentRef.current||dir!==directionRef.current)return;
    setPreview({seam,cost,energy});
    const flow=workflowRef.current;if(flow?.phase==="computing")updateWorkflow({...flow,phase:"seam"});
  },[updateWorkflow]);
  useEffect(()=>{
    if(!workflow||workflow.paused||!image)return;
    const token=generation.current;
    if(workflow.phase!=="seam"&&workflow.phase!=="removed")return;
    const timer=window.setTimeout(()=>{
      if(token!==generation.current)return;
      if(workflow.phase==="seam"){
        if(workflow.mode==="preview"){updateWorkflow({...workflow,phase:"complete"});return;}
        if(!preview)return;
        try{
          const next=removeSeam(image,preview.seam,direction);
          setHistory(rows=>[...rows,{before:`${image.width} × ${image.height}`,after:`${next.width} × ${next.height}`,cost:preview.cost,energyPixels:live?.energyDone??0,dpPixels:live?.dpDone??0}]);
          currentRef.current=next;setImage(next);setPreview(null);setLive(null);setFocus(null);setViewport(null);
          updateWorkflow({...workflow,phase:"removed",completed:workflow.completed+1});
        }catch(problem){reportRunError(problem instanceof Error?problem.message:"Không thể xóa seam.");}
      }else if((direction==="vertical"?image.width:image.height)<=workflow.goal)updateWorkflow({...workflow,phase:"complete"});
      else{updateWorkflow({...workflow,phase:"computing"});setRunRequest(v=>v+1);}
    },workflow.phase==="seam"?650:350);
    return ()=>window.clearTimeout(timer);
  },[workflow,image,direction,preview,live,updateWorkflow,reportRunError]);
  function startWorkflow(mode:Workflow["mode"]){
    if(!image||locked)return;
    const dimension=direction==="vertical"?image.width:image.height;
    if(mode!=="preview"&&dimension<=1){setError("Kích thước đã đạt 1 pixel.");return;}
    if(mode==="target"&&(!Number.isInteger(target)||target<1||target>=dimension)){setError(`Kích thước đích phải là số nguyên từ 1 đến ${dimension-1}.`);return;}
    stopWorkflow();setPreview(null);setLive(null);setError("");setHistory([]);
    const goal=mode==="target"?target:mode==="one"?dimension-1:dimension;
    updateWorkflow({mode,phase:"computing",paused:false,goal,total:mode==="preview"?1:dimension-goal,completed:0});setRunRequest(v=>v+1);
  }
  function resetImage(){if(!original)return;stopWorkflow();currentRef.current=original;setImage(original);setPreview(null);setLive(null);setFocus(null);setViewport(null);setHistory([]);setError("");setZoom(1);setTarget(Math.max(1,(direction==="vertical"?original.width:original.height)-20));}
  function download(){if(!image)return;const canvas=document.createElement("canvas");canvas.width=image.width;canvas.height=image.height;canvas.getContext("2d")!.putImageData(new ImageData(new Uint8ClampedArray(image.data),image.width,image.height),0,0);canvas.toBlob(blob=>{if(!blob)return;const url=URL.createObjectURL(blob),link=document.createElement("a");link.href=url;link.download="seam-carving.png";link.click();window.setTimeout(()=>URL.revokeObjectURL(url),1000);},"image/png");}
  const loadSource=useCallback(async(src:string,label:string)=>{
    stopWorkflow();
    setProtectionSource(null);
    const token=++generation.current;
    setLoading(true);setError("");setNotice("");
    try{
      const input=new Image();input.src=src;await input.decode();
      if(token!==generation.current)return;
      if(!input.naturalWidth||!input.naturalHeight)throw new Error("Ảnh không hợp lệ.");
      const scale=Math.min(1,640/Math.max(input.naturalWidth,input.naturalHeight));
      const width=Math.max(1,Math.round(input.naturalWidth*scale)),height=Math.max(1,Math.round(input.naturalHeight*scale));
      const canvas=document.createElement("canvas");canvas.width=width;canvas.height=height;
      const ctx=canvas.getContext("2d",{willReadFrequently:true})!;ctx.drawImage(input,0,0,width,height);
      const raster:Raster={width,height,data:ctx.getImageData(0,0,width,height).data,mask:new Uint8Array(width*height)};
      currentRef.current=raster;setImage(raster);setOriginal(raster);setHistory([]);setTarget(Math.max(1,(directionRef.current==="vertical"?width:height)-20));setName(label);setLive(null);setPreview(null);setFocus(null);setViewport(null);setZoom(1);
      if(scale<1)setNotice(`Ảnh làm việc ${width} × ${height}; tọa độ và mọi giá trị DP dùng các pixel của ảnh này.`);
      return raster;
    }catch(problem){if(token===generation.current)setError(problem instanceof Error?problem.message:"Không thể mở ảnh.");}
    finally{if(token===generation.current)setLoading(false);}
  },[stopWorkflow]);
  function loadFile(file?:File){
    if(!file)return;
    if(!["image/png","image/jpeg"].includes(file.type)){setError("Chỉ hỗ trợ PNG hoặc JPEG.");return;}
    if(file.size>12*1024*1024){setError("Giới hạn ảnh 12 MB.");return;}
    const url=URL.createObjectURL(file);void loadSource(url,file.name).finally(()=>URL.revokeObjectURL(url));
  }
  async function openProtectionDemo(){
    const raster=await loadSource("/samples/protection.png","Ví dụ bảo vệ điểm ảnh · IMG-05");
    if(!raster)return;
    directionRef.current="vertical";setDirection("vertical");setProtectionSource(raster);
    setBrush(1);setInspectMode(true);setView({image:true,energy:false,mask:true,seam:true});
  }
  function runProtectionDemo(mode:ProtectionMode){
    if(!protectionSource||locked)return;
    stopWorkflow();
    const mask=new Uint8Array(protectionSource.width*protectionSource.height);
    if(mode==="protected"||mode==="remove")mask[2*protectionSource.width+2]=1;
    if(mode==="blocked")mask.fill(1,2*protectionSource.width,3*protectionSource.width);
    const raster={...protectionSource,mask};
    currentRef.current=raster;setImage(raster);setOriginal(protectionSource);
    directionRef.current="vertical";setDirection("vertical");setTarget(3);
    setPreview(null);setLive(null);setHistory([]);setError("");setFocus({image:raster,x:2,y:2});
    setInspectMode(true);setZoom(1);setView({image:true,energy:false,mask:true,seam:true});
    updateWorkflow({mode:mode==="remove"?"one":"preview",phase:"computing",paused:false,
      goal:mode==="remove"?3:4,total:mode==="remove"?1:0,completed:0});
    setRunRequest(v=>v+1);
  }
  function changeDirection(next:Direction){stopWorkflow();setProtectionSource(null);directionRef.current=next;setDirection(next);setTarget(Math.max(1,(next==="vertical"?image?.width??1:image?.height??1)-20));setPreview(null);setLive(null);setError("");}
  const replaceMask=useCallback((mask:Uint8Array)=>{
    const current=currentRef.current;if(!current)return;
    updateWorkflow(null);const next={...current,mask};currentRef.current=next;setImage(next);setPreview(null);setLive(null);setError("");
  },[updateWorkflow]);
  const commitMask=useCallback((raster:Raster,mask:Uint8Array)=>{if(raster===currentRef.current)replaceMask(mask);},[replaceMask]);
  function toggleMask(x:number,y:number){
    const current=currentRef.current;if(!current||locked||x<0||y<0||x>=current.width||y>=current.height)return;
    const mask=new Uint8Array(current.mask),index=y*current.width+x;mask[index]=mask[index]?0:1;replaceMask(mask);
  }
  const inspectPixel=useCallback((x:number,y:number)=>{const current=currentRef.current;if(current)setFocus({image:current,x,y});},[]);
  const status=loading?"Đang mở ảnh":error?"Lỗi":!image?"Chưa có đầu vào":!live?"Chuẩn bị E":live.phase==="blocked"?"Mask chặn seam":live.phase==="done"?"DP hoàn tất":busy?"DP đang chạy":"DP tạm dừng";
  return <div className="app dp-only">
    <header className="topbar"><a className="brand" href="#top"><span className="brand-mark">D</span><span>DP<span className="brand-light"> LAB</span></span></a><nav><a href="#workspace">Đầu vào</a><a href="#algorithm">Trực quan DP</a></nav><span className="course">CS112 · QUY HOẠCH ĐỘNG</span></header>
    <main id="top">
      <section className="intro"><div><h1>Theo dõi DP trên từng pixel</h1><p>Ảnh thật → năng lượng E → bảng D → truy vết seam.</p></div></section>
      <section className="workspace" id="workspace">
        <div className="workspace-grid">
          <aside className="sidebar">
            <details className="panel side-panel input-tools" open={!image}><summary>{image?`Đầu vào: ${name}`:"Chọn ảnh đầu vào"}</summary>
              <div className="upload" onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();loadFile(e.dataTransfer.files[0]);}}><strong>Ảnh dùng để tạo đầu vào E</strong><span>PNG / JPEG, tối đa 12 MB</span><button onClick={()=>fileInput.current?.click()}>Chọn từ máy</button><input ref={fileInput} type="file" accept="image/png,image/jpeg" hidden onChange={e=>{loadFile(e.target.files?.[0]);e.target.value="";}} /></div>
              <span className="field-label">Ảnh mẫu</span><div className="sample-list">{samples.map(sample=><button key={sample.name} onClick={()=>void loadSource(sample.file,sample.name)} className={name===sample.name?"selected":""}><img className="sample-thumb" src={sample.file} alt=""/><span><strong>{sample.name}</strong><small>{sample.note}</small></span></button>)}</div>
              {image&&<p className="meta-line">{image.width} × {image.height} pixel đầu vào</p>}
            </details>
            <button className="protection-launch" disabled={locked} onClick={()=>void openProtectionDemo()}>Ví dụ bảo vệ điểm ảnh</button>
          </aside>
          {notice&&<p className="notice" role="status">{notice}</p>}
          {error&&<p className="error" role="alert">{error}</p>}
          <div className="main-panel">
            {protectionSource&&<ProtectionDemo source={protectionSource} image={direction==="vertical"?image:null}
              result={direction==="vertical"?preview:null} phase={live?.image===image?live.phase:undefined}
              disabled={locked} onRun={runProtectionDemo}/>}
            <div className="image-workspace"><div className="panel display-panel">
              <div className="display-head"><div><span className="eyebrow">ẢNH ĐANG XỬ LÝ</span><h3>{name||"Chọn ảnh để bắt đầu"}</h3></div><span className={`status ${error||live?.phase==="blocked"?"status-error":""}`}>{status}</span></div>
              <div className="dp-image-controls"><div className="segmented trace-config" aria-label="Hướng DP"><button className={direction==="vertical"?"active":""} disabled={!image||locked} onClick={()=>changeDirection("vertical")}>DP dọc</button><button className={direction==="horizontal"?"active":""} disabled={!image||locked} onClick={()=>changeDirection("horizontal")}>DP ngang</button></div><div className="zoom-tools"><button aria-label="Thu nhỏ ảnh hiển thị" disabled={!image||zoom<=.5} onClick={()=>setZoom(v=>Math.max(.5,v/1.5))}>−</button><button className="zoom-reset" title="Vừa khung" disabled={!image} onClick={()=>setZoom(1)}>{Math.round(zoom*100)}%</button><button aria-label="Phóng to ảnh hiển thị" disabled={!image||zoom>=8} onClick={()=>setZoom(v=>Math.min(8,v*1.5))}>+</button></div></div>
              <div className="mask-toolbar" aria-label="Công cụ ảnh"><div className="control-row"><button className={inspectMode?"active-tool":""} disabled={!image||locked} onClick={()=>setInspectMode(true)}>Xem pixel</button><button className={!inspectMode&&!eraser?"active-tool":""} disabled={!image||locked} onClick={()=>{setInspectMode(false);setEraser(false);}}>Cọ vẽ</button><button className={!inspectMode&&eraser?"active-tool":""} disabled={!image||locked} onClick={()=>{setInspectMode(false);setEraser(true);}}>Tẩy</button></div><label className="brush-size">Cọ <input aria-label="Cỡ cọ" type="range" min="1" max="80" value={brush} disabled={!image||locked} onChange={e=>setBrush(Number(e.target.value))}/><b>{brush} px</b></label><button className="text-button" disabled={!image||locked} onClick={()=>image&&replaceMask(new Uint8Array(image.width*image.height))}>Xóa mask</button></div>
              <ImagePanel image={image} energy={live?.image===image?live.energy:null} preview={preview} direction={direction} view={view} brush={brush} eraser={eraser} zoom={zoom} inspecting={inspectMode} viewport={viewport} live={live} onMaskCommit={commitMask} onInspect={inspectPixel} disabled={!image||locked}/>
              <div className="control-row view-controls">{(["image","energy","mask","seam"] as const).map((key,index)=><label key={key}><input type="checkbox" checked={view[key]} onChange={e=>setView(v=>({...v,[key]:e.target.checked}))}/>{["Ảnh","Energy","Mask","Seam"][index]}</label>)}</div>
              <div className="display-footer"><div className="legend"><span><i className="legend-dot blue"/> Đường tới tiền nhiệm</span><span><i className="legend-dot yellow"/> Đường được chọn / seam</span><span><i className="legend-dot pink"/> D = ∞ do mask</span></div></div>
            </div>
            {image&&<div className="dp-result" role="status"><strong>Kết quả của DP</strong><span>{preview?`Seam ${direction==="vertical"?"dọc":"ngang"}: ${preview.seam.length} pixel`:"Chưa có seam hoàn tất"}</span><span>Tổng năng lượng tối thiểu: {preview?formatCost(preview.cost):"—"}</span></div>}
            <section className="panel workflow-panel"><h3>Thao tác ảnh</h3><div className="control-row"><button disabled={!image||locked} onClick={()=>startWorkflow("preview")}>Xem một seam</button><button disabled={!image||locked} onClick={()=>startWorkflow("one")}>Xóa một seam</button><button disabled={!original||loading} onClick={resetImage}>Reset ảnh gốc</button><button disabled={!image||locked} onClick={download}>Tải PNG</button></div><div className="resize-row"><label className="target-label">{direction==="vertical"?"Rộng":"Cao"} đích (px)<input aria-label="Kích thước đích" type="number" min="1" max={image?(direction==="vertical"?image.width:image.height)-1:1} value={target} disabled={!image||locked} onChange={e=>setTarget(Number(e.target.value))}/></label><button className="primary-action" disabled={!image||locked} onClick={()=>startWorkflow("target")}>Thu nhỏ đến đích</button></div>
            <div className="control-row"><button disabled={!active} onClick={()=>workflow&&updateWorkflow({...workflow,paused:!workflow.paused})}>{workflow?.paused?"Tiếp tục":"Tạm dừng"}</button><button disabled={!active} onClick={()=>{stopWorkflow();setPreview(null);setLive(null);}}>Hủy</button></div>
            <p className="workflow-status" role="status">{workflow?<>{workflow.paused?"Đã tạm dừng":workflow.phase==="complete"?"Hoàn tất":workflow.phase==="blocked"?"Mask chặn mọi seam":workflow.phase==="removed"?"Đã xóa seam, chuẩn bị ảnh mới":workflow.phase==="seam"?"Đã tìm seam": "Đang chạy DP"} · Đã xóa {workflow.completed}/{workflow.mode==="preview"?0:workflow.total} seam</>:"Sẵn sàng chạy một lượt DP hoặc thu nhỏ ảnh."}</p>
            <details><summary>Lịch sử xóa seam ({history.length})</summary><div className="table-scroll"><table className="candidate-table removal-history"><thead><tr><th>Lượt</th><th>Trước → sau</th><th>Chi phí</th><th>Pixel E / DP</th></tr></thead><tbody>{history.map((row,index)=><tr key={index}><td>{index+1}</td><td>{row.before} → {row.after}</td><td>{formatCost(row.cost)}</td><td>{row.energyPixels} / {row.dpPixels}</td></tr>)}</tbody></table></div></details>
            </section>
            </div>
            <ImageLearningLab image={image} direction={direction} canEdit={!locked} focus={focus} onViewportChange={updateViewport} onToggleMask={toggleMask} onShowSeam={showSeam} onLiveEvent={updateLive} runRequest={runRequest} stopRequest={stopRequest} externalActive={active} externalPaused={workflow?.paused??false} workflowStage={active||workflow?.phase==="blocked"?workflow?.phase:undefined} onRunError={reportRunError} onBusyChange={updateBusy}/>
          </div>
        </div>
        {original&&image&&<Comparison original={original} current={image}/>}
      </section>
    </main><footer><span>DP LAB · CS112</span><span>DpStepper.step() / core.ts</span></footer>
  </div>;
}
