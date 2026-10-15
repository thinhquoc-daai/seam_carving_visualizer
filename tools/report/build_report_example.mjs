import {build} from 'vite';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {inflateSync} from 'node:zlib';
import {createHash} from 'node:crypto';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
const bundle=await build({configFile:false,logLevel:'silent',build:{write:false,minify:false,target:'es2022',lib:{entry:resolve(root,'src/core.ts'),formats:['es']}}});
const chunk=(Array.isArray(bundle)?bundle[0]:bundle).output.find(c=>c.type==='chunk'&&c.isEntry);
const core=await import('data:text/javascript;base64,'+Buffer.from(chunk.code).toString('base64'));
const manifest=JSON.parse(readFileSync(resolve(root,'testcases/manifest.json'),'utf8'));
const fixture=manifest.cases.find(c=>c.id==='IMG-05');
const image={width:fixture.width,height:fixture.height,data:new Uint8ClampedArray(readFileSync(resolve(root,fixture.files.rgba.path))),mask:new Uint8Array(readFileSync(resolve(root,fixture.files.mask.path)))};
const expected=JSON.parse(readFileSync(resolve(root,fixture.files.expected.path),'utf8'));
const energy=core.energyOf(image), dp=new core.DpStepper(energy,image.mask,image.width,image.height);
const instructions=[];
while(!dp.done){const event=dp.stepInstruction();if(event)instructions.push(event);}
const vertical=dp.result(), horizontal=core.findSeam(image,'horizontal');
const oracle=inflateSync(readFileSync(resolve(root,expected.directions.vertical.arrays.path)));
for(let i=0;i<20;i++){
  if(Math.abs(energy[i]-oracle.readDoubleLE(i*8))>1e-8||Math.abs(dp.dist[i]-oracle.readDoubleLE(160+i*8))>1e-8||dp.parent[i]!==oracle.readInt32LE(320+i*4))throw Error('Full oracle mismatch');
}
const assertSeam=(result,target)=>{if(Math.abs(result.cost-target.cost)>1e-7||JSON.stringify(result.seam)!==JSON.stringify(target.seam))throw Error('Seam mismatch');};
assertSeam(vertical,expected.directions.vertical);assertSeam(horizontal,expected.directions.horizontal);
const rows=(values,w=image.width)=>Array.from({length:values.length/w},(_,y)=>Array.from(values.slice(y*w,(y+1)*w)));
const cells=instructions.filter(e=>e.complete&&['cell','init'].includes(e.event.kind)).map(e=>({x:e.event.x,y:e.event.y,energy:energy[e.event.y*image.width+e.event.x],candidates:e.event.candidates,parent:e.event.chosen,distance:e.event.value}));
const rounds=[];let current=image;
for(const target of expected.directions.vertical.rounds){const result=core.findSeam(current,'vertical');assertSeam(result,target);const next=core.removeSeam(current,result.seam,'vertical');if(createHash('sha256').update(next.data).digest('hex')!==target.rgbaSha256)throw Error('Removal mismatch');rounds.push({inputWidth:current.width,inputHeight:current.height,seam:result.seam,cost:result.cost,outputWidth:next.width,outputHeight:next.height,energy:rows(core.energyOf(current),current.width),rgbaSha256:target.rgbaSha256});current=next;}
const masked={...image,mask:new Uint8Array(image.mask)};masked.mask[2*image.width+2]=1;
const maskedResult=core.findSeam(masked,'vertical');
const detail=core.energyDetailAt(image,2,2);
const code=readFileSync(resolve(root,'src/core.ts'),'utf8').split(/\r?\n/);
const sample={id:'IMG-05',timestamp:new Date().toISOString(),width:image.width,height:image.height,imageFile:fixture.files.image.path,imageSha256:fixture.files.image.sha256,coreSha256:createHash('sha256').update(readFileSync(resolve(root,'src/core.ts'))).digest('hex'),rgb:rows(Array.from({length:20},(_,i)=>Array.from(image.data.slice(i*4,i*4+3)))),energy:rows(energy),distance:rows(dp.dist),parent:rows(dp.parent),vertical:{cost:vertical.cost,seam:vertical.seam},horizontal:{cost:horizontal.cost,seam:horizontal.seam},cells,instructions,detailAt22:detail,rounds,masked:{pixel:{x:2,y:2},cost:maskedResult.cost,seam:maskedResult.seam,distance:rows(maskedResult.dist),parent:rows(maskedResult.parent)},sourceExcerpt:code.map((line,i)=>({line:i+1,text:line})).filter(r=>r.line>=128&&r.line<=154&&!r.text.includes('yield emit'))};
writeFileSync(resolve(root,'docs/assets/example.json'),JSON.stringify(sample,(_,v)=>typeof v==='number'&&!Number.isFinite(v)?String(v):v,2));
console.log(JSON.stringify({id:sample.id,vertical:sample.vertical,horizontal:sample.horizontal,cells:cells.length,instructions:instructions.length,masked:sample.masked.seam,oracle:'MATCH'}));
