import type { LiveEvent, PixelPoint } from "./learningSession";
import type { Direction } from "./core";
const fmt=(value:number|null)=>value===null||Number.isNaN(value)?"—":Number.isFinite(value)?value.toFixed(1):"∞";
const point=(p:PixelPoint|null)=>p?`(${p.x}, ${p.y})`:"—";

/** Read the same instruction snapshot as the image, grid and source viewer. */
export default function DecisionStep({event,energy,protectedPixel,direction}:{event:LiveEvent;energy:number;protectedPixel:boolean;direction:Direction}){
  if(event.kind!=="init"&&event.kind!=="cell")return null;
  const state=event.decision;if(!state)return <p>Đang chuẩn bị trạng thái DP tại pixel này.</p>;
  const source=event.execution?.source,complete=!event.execution||event.execution.complete;
  const blocked=!protectedPixel&&complete&&!state.distanceWritten;
  const action=protectedPixel?"Mask cấm trạng thái này"
    :source?.startsWith("const value =")?`Đọc D của tiền nhiệm ${point(state.considered)}`
    :source==="if (value < best) {"?`So sánh với best: ${state.comparison?"ứng viên tốt hơn":"giữ best hiện tại"}`
    :source==="best = value;"?"Cập nhật chi phí tốt nhất tạm thời"
    :source==="chosen = px;"?"Ghi tiền nhiệm được chọn tạm thời"
    :source==="this.dist[i] = this.energy[i] + best;"?"Ghi chi phí đường đi vào D"
    :source==="this.parent[i] = chosen;"?"Lưu quyết định vào parent"
    :complete?blocked?"Không có đường đi khả thi":"Hoàn tất quyết định tại pixel"
    :event.kind==="init"?"Khởi tạo tại biên bắt đầu":"Đang xét các đường đi từ tiền nhiệm";
  return <div className="dp-decision" aria-label="Quyết định DP tại pixel hiện tại">
    <header className="decision-focus"><strong>Pixel ({event.x}, {event.y})</strong><span>E = {fmt(energy)}</span></header>
    <p className="decision-action" role="status">{action}</p>
    {protectedPixel?<p>Vùng bảo vệ đặt D = ∞; thuật toán không ghi parent cho pixel này.</p>:event.kind==="init"?<p>Biên bắt đầu: chưa có tiền nhiệm, đặt best = 0 rồi ghi D = E.</p>:<>
      <p className="decision-context">D ở {direction==="vertical"?"hàng":"cột"} trước là chi phí các đường đã tính, được dùng lại tại đây.</p>
      <div className="dp-predecessors">{state.predecessors.map(c=><div key={`${c.x}-${c.y}`} className={`${c.selected?"dp-picked":""} ${c.examining?"dp-examining":""}`} data-read={c.read}>
        <span>D({c.x},{c.y})</span><strong>{fmt(c.value)}</strong><small>{c.examining?c.read?"Đang xét":"Sắp đọc":c.selected?"chosen tạm thời":c.read?"Đã đọc":"Chưa đọc"}</small>
      </div>)}</div>
      <div className="decision-temporary"><span>best tạm thời <b>{fmt(state.best)}</b></span><span>chosen <b>{point(state.chosen)}</b></span></div>
    </>}
    <div className="dp-equation" aria-label="Phép tính DP tại pixel">{protectedPixel?<span>Mask cấm: D = <strong>∞</strong></span>:<><span>E pixel <b>{fmt(state.energy)}</b></span><span>+</span><span>{event.kind==="init"?"best ở biên":"best từ D trước"}<b>{fmt(state.best)}</b></span><span>{state.distanceWritten||blocked?"=":"→"}</span><span>D đã ghi <strong>{blocked?"∞":fmt(state.distance)}</strong></span></>}</div>
    <div className="decision-stored" aria-label="Trạng thái đã lưu"><span>D</span><strong>{protectedPixel||blocked?"∞":state.distanceWritten?fmt(state.distance):"Chưa ghi"}</strong><span>parent</span><strong>{state.parentWritten?state.parent?point(state.parent):"−1 · biên bắt đầu":complete?"−1 · không có đường":"Chưa ghi"}</strong></div>
    {!state.distanceWritten&&!protectedPixel&&!blocked&&<p className="decision-note">D chưa được ghi. Giá trị best hiện tại vẫn có thể đổi khi xét tiền nhiệm tiếp theo.</p>}
    {state.parentWritten&&state.parent&&<p className="decision-note">Đường vàng nối đường đã lưu tới {point(state.parent)} với pixel hiện tại. D là tổng E của cả đường.</p>}
    {blocked&&<p>Toàn bộ tiền nhiệm có D = ∞, nên không thể đi tới pixel này.</p>}
    {state.proposedPath.length>0&&!state.parentWritten&&<p className="decision-note">Đường vàng là phương án từ chosen hiện tại; quyết định chưa lưu vào parent.</p>}
    {!!event.optimalPath?.length&&<details className="dp-path-coordinates"><summary>Đường đã lưu: {event.optimalPath.length} pixel · ΣE = {fmt(state.distance)}</summary><p>{event.optimalPath.map(p=>point(p)).join(" → ")}</p></details>}
  </div>;
}
