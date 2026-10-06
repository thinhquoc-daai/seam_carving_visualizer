import {describe,it,expect} from "vitest";
import {LearningSession} from "./learningSession";
const image=()=>({width:3,height:3,data:Uint8ClampedArray.from({length:36},(_,i)=>i*19%256),mask:new Uint8Array(9)});
describe("same-pixel decision snapshots",()=>{
 for(const direction of ["vertical","horizontal"] as const)it(`keeps read, provisional choice and committed writes distinct in ${direction}`,()=>{
  const session=new LearningSession(image(),direction);session.prepareEnergy();let sawDistanceOnly=false,sawParent=false,sawCompare=false,sawFirst=false;
  for(let guard=0;guard<1000;guard++){
   const batch=session.advanceLine(),event=batch.lastEvent;
   if(event?.decision){
    const d=event.decision;
    if(!sawFirst){expect(event.execution?.locals.best).toBeUndefined();expect(event.execution?.locals.chosen).toBeUndefined();expect(d.distance).toBeNull();sawFirst=true;}
    if(event.execution?.source.startsWith("const value =")){expect(d.considered).not.toBeNull();expect(d.predecessors.filter(c=>c.examining)).toHaveLength(1);expect(d.predecessors.find(c=>c.examining)?.read).toBe(true);}
    if(event.execution?.source==="if (value < best) {"){expect(d.comparison).toBe(event.execution.locals.value<event.execution.locals.best);sawCompare=true;}
    if(event.execution?.source==="this.dist[i] = this.energy[i] + best;"){expect(d.distanceWritten).toBe(true);expect(d.parentWritten).toBe(false);expect(d.distance).toBe(d.energy+d.best!);sawDistanceOnly=true;}
    if(event.execution?.source==="this.parent[i] = chosen;"&&event.kind==="cell"){expect(d.parentWritten).toBe(true);expect(d.parent).toEqual(d.chosen);expect(d.proposedPath.at(-1)).toEqual({x:event.x,y:event.y});sawParent=true;}
    if(direction==="horizontal")for(const c of d.predecessors){expect(c.x).toBe(event.x-1);expect(Math.abs(c.y-event.y)).toBeLessThanOrEqual(1);}
   }
   if(batch.phase==="done"||batch.phase==="blocked")break;
  }
  expect(sawDistanceOnly&&sawParent&&sawCompare).toBe(true);
 });
 it("marks unreachable states without inventing a D or parent write",()=>{
  const input=image();input.mask.set([1,1,1],0);const session=new LearningSession(input,"vertical");session.prepareEnergy();let blockedCell=false,batch=session.advance(1);
  while(batch.phase!=="blocked"&&batch.phase!=="done"){
   if(batch.lastEvent?.kind==="cell"){const d=batch.lastEvent.decision!;expect(d.distanceWritten).toBe(false);expect(d.parentWritten).toBe(false);expect(d.distance).toBeNull();expect(d.best).toBe(Infinity);blockedCell=true;}
   batch=session.advance(1);
  }
  expect(batch.phase).toBe("blocked");expect(blockedCell).toBe(true);
 });
 it("does not publish a traceback pixel twice when switching to fast mode",()=>{
  const session=new LearningSession(image(),"vertical");session.prepareEnergy();session.advance(4096);session.advance(4096);
  let first=session.advanceLine();while(!first.traceUpdates.length)first=session.advanceLine();
  const rest=session.advance(4096);expect(rest.traceUpdates).not.toContainEqual(first.traceUpdates[0]);expect(rest.traceDone).toBe(3);
 });
});
