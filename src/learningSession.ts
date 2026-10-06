import {DpStepper,energyDetailAt,transpose,transposeValues,type Direction,type Raster,type CellEvent} from "./core";

export type LivePhase="energy"|"dp"|"choose"|"trace"|"done"|"blocked";
export type PixelPoint={x:number;y:number};
export type DpSnapshot={energy:number;distance:number|null;distanceWritten:boolean;parent:PixelPoint|null;parentWritten:boolean;best:number|null;considered:PixelPoint|null;chosen:PixelPoint|null;predecessors:{x:number;y:number;value:number;read:boolean;examining:boolean;selected:boolean}[];proposedPath:PixelPoint[];comparison:boolean|null};
export type LiveEvent={kind:"energy"|"init"|"cell"|"end"|"trace";x:number;y:number;value:number;chosen:PixelPoint|null;candidates:{x:number;y:number;value:number;path?:PixelPoint[]}[];optimalPath?:PixelPoint[];dx2?:number;dy2?:number;neighbors?:PixelPoint[];decision?:DpSnapshot;execution?:{source:string;complete:boolean;locals:Record<string,number>}};
export type LearningBatch={phase:LivePhase;energyDone:number;dpDone:number;traceDone:number;steps:number;totalPixels:number;cost:number|null;lastEvent:LiveEvent|null;energyUpdates:{index:number;value:number}[];dpUpdates:{index:number;value:number;parent:number}[];traceUpdates:{x:number;y:number}[]};

export class LearningSession{
  readonly totalPixels:number;
  readonly energy:Float64Array;
  private energyDone=0;
  private dpDone=0;
  private traceDone=0;
  private steps=0;
  private stepper:DpStepper|null=null;
  private phase:LivePhase="energy";
  private cost:number|null=null;
  private distanceWritten:Uint8Array;
  private parentWritten:Uint8Array;
  private tracePublished:Uint8Array;
  constructor(readonly image:Raster,readonly direction:Direction){
    if(image.width<1||image.height<1||image.data.length!==image.width*image.height*4||image.mask.length!==image.width*image.height)throw new Error("Ảnh không hợp lệ.");
    this.totalPixels=image.width*image.height;
    this.energy=new Float64Array(this.totalPixels).fill(NaN);
    this.distanceWritten=new Uint8Array(this.totalPixels);this.parentWritten=new Uint8Array(this.totalPixels);
    this.tracePublished=new Uint8Array(this.totalPixels);
  }
  private physical(x:number,y:number){return this.direction==="vertical"?{x,y}:{x:y,y:x};}
  private normalize(event:CellEvent):LiveEvent{
    const point=event.x<0?{x:-1,y:-1}:this.physical(event.x,event.y);
    const predecessorY=event.y-1;
    return {kind:event.kind as LiveEvent["kind"],...point,value:event.value,
      chosen:(event.kind!=="cell"&&event.kind!=="init")||event.chosen<0||predecessorY<0?null:this.physical(event.chosen,predecessorY),
      candidates:event.candidates.map(c=>({...this.physical(c.x,predecessorY),value:c.value}))};
  }
  /** Read the actual saved parents; do not run a second search for the visualization. */
  private savedPath(point:PixelPoint):PixelPoint[]{
    const stepper=this.stepper!;
    let x=this.direction==="vertical"?point.x:point.y;
    const y=this.direction==="vertical"?point.y:point.x;
    const path:PixelPoint[]=[];
    for(let row=y;row>=0&&x>=0;row--){
      path.push(this.physical(x,row));
      x=stepper.parent[row*stepper.width+x];
    }
    return path.reverse();
  }
  /** Inspect values already present in this run; no second min/search is performed. */
  private decisionSnapshot(event:LiveEvent):DpSnapshot{
    const dp=this.stepper!,x=this.direction==="vertical"?event.x:event.y,y=this.direction==="vertical"?event.y:event.x;
    const index=event.y*this.image.width+event.x,internal=y*dp.width+x,locals=event.execution?.locals;
    const considered=y>0&&locals?.px!==undefined?this.physical(locals.px,y-1):null;
    const same=(a:PixelPoint|null,b:PixelPoint)=>a?.x===b.x&&a.y===b.y;
    const predecessors:DpSnapshot["predecessors"]=[];
    if(y>0)for(let px=Math.max(0,x-1);px<=Math.min(dp.width-1,x+1);px++){
      const point=this.physical(px,y-1);
      predecessors.push({...point,value:dp.dist[(y-1)*dp.width+px],read:event.candidates.some(c=>same(c,point))||(same(considered,point)&&locals?.value!==undefined),examining:same(considered,point),selected:same(event.chosen,point)});
    }
    const storedParent=dp.parent[internal];
    return {energy:this.energy[index],distance:this.distanceWritten[index]?dp.dist[internal]:null,distanceWritten:!!this.distanceWritten[index],parent:storedParent>=0?this.physical(storedParent,y-1):null,parentWritten:!!this.parentWritten[index],best:locals?.best??(event.execution?null:y===0&&!this.image.mask[index]?0:event.chosen?dp.dist[(y-1)*dp.width+(this.direction==="vertical"?event.chosen.x:event.chosen.y)]:Infinity),considered,chosen:event.chosen,predecessors,proposedPath:event.chosen&&Number.isFinite(dp.dist[(y-1)*dp.width+(this.direction==="vertical"?event.chosen.x:event.chosen.y)])?[...this.savedPath(event.chosen),{x:event.x,y:event.y}]:[],comparison:locals?.accepted===undefined?null:!!locals.accepted};
  }
  /** Prepare E as input. No DP cell is evaluated by this operation. */
  prepareEnergy():LearningBatch{
    if(this.phase!=="energy")throw new Error("Năng lượng đã được chuẩn bị; không tính ô DP trong bước chuẩn bị đầu vào.");
    const updates:LearningBatch["energyUpdates"]=[];
    let batch:LearningBatch;
    do{
      batch=this.advance(4096);
      updates.push(...batch.energyUpdates);
    }while(batch.phase==="energy");
    return {...batch,lastEvent:null,energyUpdates:updates};
  }
  advanceLine():LearningBatch{
    if(this.phase==="energy")return this.prepareEnergy();
    const dpUpdates:LearningBatch["dpUpdates"]=[],traceUpdates:LearningBatch["traceUpdates"]=[];
    const instruction=this.stepper!.stepInstruction();
    let lastEvent:LiveEvent|null=null;
    if(instruction){
      const event=instruction.event;
      lastEvent={...this.normalize(event),execution:{source:instruction.source,complete:instruction.complete,locals:instruction.locals}};
      if(event.kind==="cell"||event.kind==="init"){
        const point=this.physical(event.x,event.y),index=point.y*this.image.width+point.x;
        if(instruction.write==="dist")this.distanceWritten[index]=1;
        if(instruction.write==="parent")this.parentWritten[index]=1;
        if(instruction.write==="dist"||instruction.write==="parent"||instruction.complete)dpUpdates.push({index,value:event.value,parent:this.stepper!.parent[event.y*this.stepper!.width+event.x]});
        if(instruction.complete){this.dpDone++;if(this.dpDone===this.totalPixels)this.phase="choose";}
        lastEvent.candidates=lastEvent.candidates.map(c=>({...c,path:Number.isFinite(c.value)?this.savedPath(c):[]}));
        if(instruction.complete&&Number.isFinite(event.value))lastEvent.optimalPath=this.savedPath(lastEvent);
        lastEvent.decision=this.decisionSnapshot(lastEvent);
      }else if(event.kind==="end"&&instruction.complete){this.cost=Number.isFinite(event.value)?event.value:null;this.phase=event.x<0?"blocked":"trace";}
      else if(event.kind==="trace"){
        if(instruction.write==="trace"){const p=this.physical(event.x,event.y),index=p.y*this.image.width+p.x;if(!this.tracePublished[index]){traceUpdates.push(p);this.tracePublished[index]=1;}}
        if(instruction.complete){this.traceDone++;if(this.stepper!.done)this.phase="done";}
      }
      this.steps++;
    }
    return {phase:this.phase,energyDone:this.energyDone,dpDone:this.dpDone,traceDone:this.traceDone,steps:this.steps,totalPixels:this.totalPixels,cost:this.cost,lastEvent,energyUpdates:[],dpUpdates,traceUpdates};
  }
  advance(requested:number):LearningBatch{
    const count=Math.max(1,Math.min(4096,Math.floor(requested)||1));
    const energyUpdates:LearningBatch["energyUpdates"]=[],dpUpdates:LearningBatch["dpUpdates"]=[],traceUpdates:LearningBatch["traceUpdates"]=[];
    let lastEvent:LiveEvent|null=null;
    for(let step=0;step<count && this.phase!=="done"&&this.phase!=="blocked";step++){
      const phaseBefore=this.phase;
      if(this.phase==="energy"){
        const index=this.energyDone++,x=index%this.image.width,y=Math.floor(index/this.image.width);
        const detail=energyDetailAt(this.image,x,y);
        this.energy[index]=detail.energy;energyUpdates.push({index,value:detail.energy});
        lastEvent={kind:"energy",x,y,value:detail.energy,dx2:detail.dx2,dy2:detail.dy2,neighbors:detail.neighbors,chosen:null,candidates:[]};
        if(this.energyDone===this.totalPixels){
          const oriented=this.direction==="vertical"?this.image:transpose(this.image);
          const energy=this.direction==="vertical"?this.energy:transposeValues(this.energy,this.image.width,this.image.height);
          this.stepper=new DpStepper(energy,oriented.mask,oriented.width,oriented.height);
          this.phase="dp";
        }
      }else{
        const event=this.stepper!.step();
        if(!event){this.phase="done";break;}
        lastEvent=this.normalize(event);
        if(event.kind==="init"||event.kind==="cell"){
          this.dpDone++;
          const {x,y}=this.physical(event.x,event.y);
          dpUpdates.push({index:y*this.image.width+x,value:event.value,parent:event.chosen});
          if(Number.isFinite(event.value)){this.distanceWritten[y*this.image.width+x]=1;this.parentWritten[y*this.image.width+x]=1;}
          if(this.dpDone===this.totalPixels)this.phase="choose";
        }else if(event.kind==="end"){
          this.cost=Number.isFinite(event.value)?event.value:null;
          this.phase=event.x<0?"blocked":"trace";
        }else if(event.kind==="trace"){
          this.traceDone++;
          const p=this.physical(event.x,event.y),index=p.y*this.image.width+p.x;if(!this.tracePublished[index]){traceUpdates.push(p);this.tracePublished[index]=1;}
          if(this.stepper!.done)this.phase="done";
        }
      }
      this.steps++;
      // Return at each stage boundary so the UI can display the real workflow.
      if(this.phase!==phaseBefore)break;
    }
    // Only reconstruct paths for the displayed event, not every pixel in a fast batch.
    if(lastEvent&&(lastEvent.kind==="init"||lastEvent.kind==="cell")){
      lastEvent.candidates=lastEvent.candidates.map(candidate=>({...candidate,path:Number.isFinite(candidate.value)?this.savedPath(candidate):[]}));
      lastEvent.optimalPath=Number.isFinite(lastEvent.value)?this.savedPath(lastEvent):[];
      lastEvent.decision=this.decisionSnapshot(lastEvent);
    }
    return {phase:this.phase,energyDone:this.energyDone,dpDone:this.dpDone,traceDone:this.traceDone,steps:this.steps,totalPixels:this.totalPixels,cost:this.cost,lastEvent,energyUpdates,dpUpdates,traceUpdates};
  }
}
