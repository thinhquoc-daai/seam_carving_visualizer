import { memo, useEffect, useRef } from "react";
import type { Raster } from "./core";

function ComparisonCanvas({original,current,mode}:{original:Raster;current:Raster;mode:"original"|"seam"|"scale"|"crop"}) {
  const ref=useRef<HTMLCanvasElement>(null);
  useEffect(()=>{
    const canvas=ref.current!;
    const source=mode==="seam"?current:original;
    canvas.width=mode==="original"?original.width:current.width;
    canvas.height=mode==="original"?original.height:current.height;
    const input=document.createElement("canvas");input.width=source.width;input.height=source.height;
    input.getContext("2d")!.putImageData(new ImageData(new Uint8ClampedArray(source.data),source.width,source.height),0,0);
    const ctx=canvas.getContext("2d")!;
    if(mode==="crop")ctx.drawImage(input,(original.width-current.width)/2,(original.height-current.height)/2,current.width,current.height,0,0,current.width,current.height);
    else ctx.drawImage(input,0,0,canvas.width,canvas.height);
  },[original,current,mode]);
  return <canvas ref={ref} style={{width:"100%",height:"auto"}} aria-label={`So sánh ${mode}`}/>;
}
export default memo(function Comparison({original,current}:{original:Raster;current:Raster}) {
  return <details className="comparison-disclosure"><summary>So sánh ảnh gốc, Seam Carving, co giãn và cắt giữa</summary><div className="compare-grid comparison">{(["original","seam","scale","crop"] as const).map((mode,index)=><figure className="compare-card" key={mode}><figcaption>{["Ảnh gốc","Seam Carving","Co giãn thông thường","Cắt giữa"][index]}</figcaption><ComparisonCanvas original={original} current={current} mode={mode}/></figure>)}</div></details>;
});
