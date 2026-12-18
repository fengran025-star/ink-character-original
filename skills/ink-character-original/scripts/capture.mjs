// Adapter for the local presentation page. Fixed pose, time and camera for all passes.
import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import {strict as assert} from 'node:assert'
import {join,resolve} from 'node:path'
import fs from 'node:fs'
const [page,job,out]=process.argv.slice(2)
if(!page||!job||!out)throw Error('Use: node capture.mjs viewer.html cameras.json new-directory')
const {shots}=JSON.parse(fs.readFileSync(job,'utf8')),seen=new Set()
assert(shots?.length && fs.statSync(page).isFile())
for (const spec of shots){
 const {key,t,deg,pitch,width,height,action}=spec
 assert(typeof key==='string'&&/^[a-zA-Z0-9_-]+$/.test(key)&&!seen.has(key.toLowerCase()))
 assert(typeof action==='string'&&action&&[t,deg,pitch].every(Number.isFinite))
 assert([width,height].every(n=>Number.isInteger(n)&&n>0&&n<=8192))
 seen.add(key.toLowerCase())
}
fs.mkdirSync(out)
const browser=await chromium.launch({channel:'chrome',headless:true,
 args:['--enable-webgl','--disable-background-timer-throttling','--force-color-profile=srgb']})
try{
 const p=await browser.newPage({viewport:{width:1248,height:760},deviceScaleFactor:1,offline:true})
 const errors=[],index=[]
 p.on('pageerror',e=>errors.push(String(e)))
 p.on('console',e=>{if(e.type()==='error')errors.push(e.text().slice(0,500))})
 p.on('request',r=>{if(!/^(file|data|blob):/.test(r.url()))errors.push('Non-local request')})
 await p.goto(pathToFileURL(resolve(page)).href+'?capture=1')
 await p.waitForFunction(()=>typeof window.renderStudy==='function',null,{timeout:50000})
 for(const {key,action,...spec} of shots){
  for(const type of ['color','wire','clay']){
   const cfg={...spec,study:{action,kit:'uniform',view:'shoulders',wire:type==='wire',clay:type!=='color'}}
   const result=await p.evaluate(async cfg=>{
    const shot=await window.renderStudy(cfg)
    const canvas=window.study?.film?.canvas??document.querySelector('#world')
    if(!canvas)throw Error('Expected a canvas after renderStudy')
    return {pixels:canvas.toDataURL('image/png').split(',')[1],width:canvas.width,height:canvas.height,
     deg:shot?.deg,pitch:shot?.pitch,shut:shot?.face?.shut,joy:shot?.face?.joy}
   },cfg)
   assert.deepEqual(errors,[])
   const {pixels,...observed}=result
   assert(pixels && result.width===spec.width && result.height===spec.height,'Check viewport and pixel ratio')
   const path=key+'-'+type+'.png'
   fs.writeFileSync(join(out,path),Buffer.from(pixels,'base64'),{flag:'wx'})
   index.push({path,cfg,observed})
  }
 }
 fs.writeFileSync(join(out,'index.json'),JSON.stringify(index,null,2)+'\n',{flag:'wx'})
}finally{await browser.close()}
