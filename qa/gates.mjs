import {spawnSync} from 'node:child_process';
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs';
import {dirname,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..'),out=resolve(root,'qa/results');mkdirSync(out,{recursive:true});
const commands=[['typecheck',['run','typecheck']],['unit',['test','--','--reporter=default','--reporter=json','--outputFile=qa/results/unit.json']],['build',['run','build']]];
const results=[];
for(const [id,args] of commands){const started=Date.now(),r=process.platform==='win32'?spawnSync('cmd.exe',['/d','/c','npm.cmd',...args],{cwd:root,encoding:'utf8',windowsHide:true}):spawnSync('npm',args,{cwd:root,encoding:'utf8'});writeFileSync(resolve(out,id+'.log'),(r.stdout??'')+(r.stderr??''));results.push({id,command:'npm '+args.join(' '),status:r.status===0?'PASS':'FAIL',exitCode:r.status,error:r.error?.message,durationMs:Date.now()-started});console.log(id,results.at(-1).status)}
const files=['src/core.ts','src/App.tsx','src/learningSession.ts','src/ImageLearningLab.tsx','src/product.css','vite.config.ts','package.json'];const fingerprint=Object.fromEntries(files.map(f=>[f,createHash('sha256').update(readFileSync(resolve(root,f))).digest('hex')]));writeFileSync(resolve(out,'gates.json'),JSON.stringify({timestamp:new Date().toISOString(),fingerprint,results},null,2));if(results.some(r=>r.status==='FAIL'))process.exitCode=1;
