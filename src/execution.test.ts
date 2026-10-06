import { describe,expect,it } from "vitest";
import { DpStepper } from "./core";
import { LearningSession } from "./learningSession";
import { sourceTrace } from "./sourceTrace";

describe("execution synchronized with actual DP writes",()=>{
  it("writes D and parent on separate resumable instructions",()=>{
    const dp=new DpStepper(new Float64Array([2,5,7,1]),new Uint8Array(4),2,2);
    dp.step();dp.step();
    const sequence:string[]=[];
    for(let i=0;i<60;i++){
      const op=dp.stepInstruction()!;sequence.push(op.source);
      if(op.write==="dist"){expect(dp.dist[2]).toBe(9);expect(dp.parent[2]).toBe(-1);}
      if(op.write==="parent"){expect(dp.parent[2]).toBe(0);expect(op.locals.best).toBe(2);}
      if(op.complete)break;
    }
    expect(sequence.filter(s=>s.startsWith("const value ="))).toHaveLength(2);
    expect(sequence.filter(s=>s==="best = value;")).toHaveLength(1);
    expect(sequence.indexOf("this.dist[i] = this.energy[i] + best;")).toBeLessThan(sequence.indexOf("this.parent[i] = chosen;"));
  });
  for(const direction of ["vertical","horizontal"] as const)it(`line execution matches fast result and source in ${direction}`,()=>{
    const image={width:3,height:2,data:Uint8ClampedArray.from({length:24},(_,i)=>i*7),mask:Uint8Array.from([0,1,0,0,0,0])};
    const slow=new LearningSession(image,direction),fast=new LearningSession(image,direction);slow.prepareEnergy();fast.prepareEnergy();
    const writes:number[]=[],traces:{x:number;y:number}[]=[];
    let batch=slow.advanceLine();
    for(let guard=0;guard<1000;guard++){
      const active=sourceTrace(batch.lastEvent,false).filter(l=>l.active);
      expect(active).toHaveLength(1);expect(active[0].code.trim()).toBe(batch.lastEvent!.execution!.source);
      writes.push(...batch.dpUpdates.map(v=>v.value));traces.push(...batch.traceUpdates);
      if(batch.phase==="done"||batch.phase==="blocked")break;
      batch=slow.advanceLine();
    }
    let full=fast.advance(4096);while(full.phase!=="done"&&full.phase!=="blocked")full=fast.advance(4096);
    expect(batch.phase).toBe(full.phase);expect(batch.cost).toBe(full.cost);expect(batch.dpDone).toBe(6);
    expect(traces).toHaveLength(direction==="vertical"?2:3);expect(writes.length).toBeGreaterThan(6);
  });
  it("can switch from line execution to fast execution inside a pixel",()=>{
    const dp=new DpStepper(new Float64Array([2,5,7,1]),new Uint8Array(4),2,2);
    dp.step();dp.step();dp.stepInstruction();dp.stepInstruction();
    expect(dp.finish()?.seam).toEqual([0,1]);expect(dp.cost).toBe(3);
  });
});
