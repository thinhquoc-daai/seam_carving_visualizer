import {build} from 'vite';
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {inflateSync} from 'node:zlib';
import os from 'node:os';
import {performance} from 'node:perf_hooks';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..'),out=resolve(root,'qa/results');mkdirSync(out,{recursive:true});
const dataRoot=existsSync(resolve(root,'testcases/manifest.json'))?resolve(root,'testcases'):resolve(root,'../../Testcase/testcases');
const filePath=(relative)=>relative.startsWith('testcases/')?resolve(dataRoot,relative.slice(10)):resolve(root,relative);
const manifest=JSON.parse(readFileSync(filePath('testcases/manifest.json'),'utf8'));
const bundled=await build({configFile:false,logLevel:'silent',build:{write:false,minify:false,target:'es2022',lib:{entry:resolve(root,'qa/runtime.ts'),formats:['es']}}});
const output=(Array.isArray(bundled)?bundled[0]:bundled).output.find(x=>x.type==='chunk'&&x.isEntry);
const core=await import('data:text/javascript;base64,'+Buffer.from(output.code).toString('base64'));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const fingerprint={};for(const file of ['src/core.ts','src/learningSession.ts','src/lessonWorker.ts','src/ImageLearningLab.tsx','src/App.tsx','src/DecisionStep.tsx','src/sourceTrace.ts','src/geometry.ts','src/product.css','package-lock.json','package.json','vite.config.ts','testcases/manifest.json','qa/run.mjs','qa/runtime.ts','qa/reference.py','qa/generate.py'])fingerprint[file]=hash(readFileSync(filePath(file)));
const environment={timestamp:new Date().toISOString(),node:process.version,os:os.type(),release:os.release(),arch:os.arch(),cpu:os.cpus()[0]?.model,logicalCpus:os.cpus().length,totalMemoryBytes:os.totalmem(),fingerprint};
const assert=(value,message)=>{if(!value)throw Error(message)};
function input(c){return {width:c.width,height:c.height,data:new Uint8ClampedArray(readFileSync(filePath(c.files.rgba.path))),mask:new Uint8Array(readFileSync(filePath(c.files.mask.path)))}}
function expected(c,direction){const meta=JSON.parse(readFileSync(filePath(c.files.expected.path),'utf8')).directions[direction],compressed=readFileSync(filePath(meta.arrays.path));assert(hash(compressed)===meta.arrays.sha256,'oracle integrity');const blob=inflateSync(compressed),n=c.width*c.height;assert(blob.length===20*n,'oracle binary length');return {...meta,energy:Array.from({length:n},(_,i)=>blob.readDoubleLE(i*8)),distance:Array.from({length:n},(_,i)=>blob.readDoubleLE(n*8+i*8)),parent:Array.from({length:n},(_,i)=>blob.readInt32LE(n*16+i*4))}}
function close(a,b,message){assert(a===b||Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=1e-8+Math.abs(b)*1e-12,`${message}: ${a} != ${b}`)}
function sameArray(a,b,message){assert(a.length===b.length,`${message}: length`);for(let i=0;i<a.length;i++)close(a[i],b[i],`${message}[${i}]`)}
function invariant(image,energy,direction,result){if(!result)return;const length=direction==='vertical'?image.height:image.width,limit=direction==='vertical'?image.width:image.height;assert(result.seam.length===length,'seam length');let sum=0;result.seam.forEach((v,i)=>{assert(Number.isInteger(v)&&v>=0&&v<limit,'seam bounds');assert(!i||Math.abs(v-result.seam[i-1])<=1,'connectivity');const index=direction==='vertical'?i*image.width+v:v*image.width+i;assert(!image.mask[index],'protected pixel');sum+=energy[index]});close(sum,result.cost,'path energy sum')}
const checks=[];
function record(id,group,run){const start=performance.now();try{const details=run()??{};checks.push({id,group,status:'PASS',durationMs:performance.now()-start,...details})}catch(error){checks.push({id,group,status:'FAIL',durationMs:performance.now()-start,error:error.message})}}
for(const c of manifest.cases){
 record(`${c.id}-FILES`,'integrity',()=>{for(const f of Object.values(c.files))assert(hash(readFileSync(filePath(f.path)))===f.sha256,`fixture hash ${f.path}`);return {dataset:c.id}});
 for(const direction of ['vertical','horizontal'])record(`${c.id}-${direction}`,'correctness',()=>{
  const image=input(c),oracle=expected(c,direction),energy=c.kind==='energy-grid'?Float64Array.from(JSON.parse(readFileSync(filePath(c.files.energy.path),'utf8'))):core.energyOf(image);
  sameArray(energy,oracle.energy,'E');
  const oriented=direction==='vertical'?image:core.transpose(image),oe=direction==='vertical'?energy:core.transposeValues(energy,image.width,image.height);
  const stepper=new core.DpStepper(oe,oriented.mask,oriented.width,oriented.height),actual=stepper.finish();
  sameArray(stepper.dist,oracle.distance,'all D');sameArray(stepper.parent,oracle.parent,'all parent');
  assert(JSON.stringify(actual?.seam??null)===JSON.stringify(oracle.seam),'seam tie policy');close(actual?.cost??null,oracle.cost,'cost');invariant(image,energy,direction,actual);
  let current=image;for(const round of oracle.rounds){const next=core.findSeam(current,direction);assert(next,'repeat seam absent');close(next.cost,round.cost,'repeat cost');assert(JSON.stringify(next.seam)===JSON.stringify(round.seam),'repeat seam');invariant(current,core.energyOf(current),direction,next);current=core.removeSeam(current,next.seam,direction);assert(current.width===round.width&&current.height===round.height,'repeat dimensions');assert(hash(current.data)===round.rgbaSha256,'repeat pixels');assert(hash(current.mask)===round.maskSha256,'repeat mask')}
  return {dataset:c.id,direction,width:c.width,height:c.height,pixels:c.width*c.height,oracle:oracle.oracle,cost:actual?.cost??null,seam:actual?.seam??null,removalRounds:oracle.rounds.length};
 });
}
for(const [name,file] of Object.entries(manifest.uiFiles))record('UIFILE-'+name,'integrity',()=>{assert(hash(readFileSync(filePath(file.path)))===file.sha256,'UI input hash');return {path:file.path}});
for(const c of manifest.invalid)record(c.id,'invalid-core',()=>{let threw=false;try{if(c.operation==='grid')new core.DpStepper(Float64Array.from(c.energy),Uint8Array.from(c.mask),c.width,c.height);else core.removeSeam(input(manifest.cases.find(x=>x.id===c.case)),c.seam,'vertical')}catch{threw=true}assert(threw,'invalid input accepted');return {reason:c.reason}});
const base=input(manifest.cases.find(c=>c.id==='IMG-05'));
record('META-01','metamorphic',()=>{const e=core.energyOf(base),a=core.findSeam(base,'vertical',e),b=core.findSeam(base,'vertical',Float64Array.from(e,x=>x+7));assert(JSON.stringify(a.seam)===JSON.stringify(b.seam),'constant shift changes seam');close(b.cost,a.cost+7*base.height,'constant shift cost')});
record('META-02','metamorphic',()=>{const e=core.energyOf(base),a=core.findSeam(base,'vertical',e),b=core.findSeam(base,'vertical',Float64Array.from(e,x=>x*2));assert(JSON.stringify(a.seam)===JSON.stringify(b.seam),'scale changes seam');close(b.cost,a.cost*2,'scale cost')});
record('META-03','metamorphic',()=>{const a=core.findSeam(base,'horizontal'),b=core.findSeam(core.transpose(base),'vertical');sameArray(a.seam,b.seam,'transpose seam');close(a.cost,b.cost,'transpose cost')});
record('META-04','metamorphic',()=>{const altered={...base,data:Uint8ClampedArray.from(base.data,(x,i)=>i%4===3?0:x)};sameArray(core.energyOf(base),core.energyOf(altered),'alpha invariance')});
record('META-05','metamorphic',()=>{const altered={...base,mask:new Uint8Array(base.mask)};altered.mask[0]=1;const a=core.findSeam(base,'vertical'),b=core.findSeam(altered,'vertical');assert(!b||b.cost+1e-8>=a.cost,'mask lowers minimum')});
const traceCase=manifest.cases.find(c=>c.id==='IMG-04'),session=new core.LearningSession(input(traceCase),'vertical');session.prepareEnergy();const trace=[];let batch;
do{batch=session.advanceLine();const e=batch.lastEvent;if(e)trace.push({step:batch.steps,source:e.execution?.source,kind:e.kind,x:e.x,y:e.y,locals:e.execution?.locals,distanceWritten:e.decision?.distanceWritten,parentWritten:e.decision?.parentWritten,distance:e.decision?.distance,parent:e.decision?.parent,phase:batch.phase,dpDone:batch.dpDone})}while(batch.phase!=='done'&&batch.phase!=='blocked');
writeFileSync(resolve(out,'instruction-trace.json'),JSON.stringify(trace,(_,v)=>v===Infinity?'Infinity':v===-Infinity?'-Infinity':v,2));
const correctness={environment,summary:{total:checks.length,passed:checks.filter(c=>c.status==='PASS').length,failed:checks.filter(c=>c.status==='FAIL').length},checks};writeFileSync(resolve(out,'correctness.json'),JSON.stringify(correctness,null,2));
const measurements=[];const repetitions=7,warmups=2;
for(const id of ['PERF-32','PERF-64','PERF-128','PERF-256','IMG-15','IMG-16'])for(const direction of ['vertical','horizontal']){
 const c=manifest.cases.find(c=>c.id===id),image=input(c),target=expected(c,direction).cost,samples=[];
 for(let run=-warmups;run<repetitions;run++){
  const t0=performance.now(),e=core.energyOf(image),t1=performance.now();
  const oriented=direction==='vertical'?image:core.transpose(image),oe=direction==='vertical'?e:core.transposeValues(e,image.width,image.height),t2=performance.now();
  const dp=new core.DpStepper(oe,oriented.mask,oriented.width,oriented.height),t3=performance.now();
  for(let i=0;i<image.width*image.height;i++)dp.step();const t4=performance.now();dp.step();const t5=performance.now();
  for(let i=0;i<oriented.height;i++)dp.step();const t6=performance.now(),result=dp.result();assert(result,'benchmark blocked');const resized=core.removeSeam(image,result.seam,direction),t7=performance.now();
  if(run>=0)samples.push({energyMs:t1-t0,orientMs:t2-t1,allocateMs:t3-t2,fillMs:t4-t3,chooseMs:t5-t4,traceMs:t6-t5,removeMs:t7-t6,totalMs:t7-t0});
  assert(resized.width*resized.height<image.width*image.height,'benchmark removal');close(result.cost,target,'benchmark result');
 }
 const stats={};for(const metric of Object.keys(samples[0])){const sorted=samples.map(s=>s[metric]).sort((a,b)=>a-b);stats[metric]={median:sorted[Math.floor(sorted.length/2)],p95:sorted[Math.ceil(.95*sorted.length)-1],min:sorted[0],max:sorted.at(-1)}}
 measurements.push({id,direction,width:c.width,height:c.height,pixels:c.width*c.height,warmups,repetitions,samples,stats});
}
const sessionMeasurements=[];for(const id of ['PERF-64','PERF-256','IMG-15']){const c=manifest.cases.find(c=>c.id===id),image=input(c),target=expected(c,'vertical').cost,samples=[];for(let run=-1;run<5;run++){const start=performance.now(),s=new core.LearningSession(image,'vertical'),ready=s.prepareEnergy();let b=ready,batches=0;while(b.phase!=='done'&&b.phase!=='blocked'){b=s.advance(4096);batches++}const elapsed=performance.now()-start;close(b.cost,target,'session benchmark cost');if(run>=0)samples.push({elapsedMs:elapsed,batches,dpPixels:b.dpDone,tracePixels:b.traceDone})}sessionMeasurements.push({id,width:c.width,height:c.height,warmups:1,repetitions:5,samples,medianMs:samples.map(s=>s.elapsedMs).sort((a,b)=>a-b)[2]})}
writeFileSync(resolve(out,'benchmark.json'),JSON.stringify({environment,method:'sequential Node/Vite-bundled production core; warmup excluded; allocation, fill, end selection, trace and removal timed separately; no GUI delay; p95 nearest-rank',measurements,sessionMeasurements},null,2));
const columns=['id','direction','width','height','pixels','energyMs','orientMs','allocateMs','fillMs','chooseMs','traceMs','removeMs','totalMs'];writeFileSync(resolve(out,'benchmark.csv'),columns.join(',')+'\n'+measurements.map(m=>columns.map(k=>m[k]??m.stats[k].median).join(',')).join('\n')+'\n');
console.log(JSON.stringify({correctness:correctness.summary,benchmarkConfigurations:measurements.length,output:out}));if(correctness.summary.failed)process.exitCode=1;
