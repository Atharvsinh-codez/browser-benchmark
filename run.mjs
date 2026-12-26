import {engines,launch,deadline} from './engines.mjs'
import {start,readBook,books,readApi,apiOutput,readRows,rows,click,winners} from './site.mjs'
import {mkdirSync,writeFileSync,appendFileSync} from 'node:fs'
import {setTimeout as delay} from 'node:timers/promises'
import {PNG} from 'pngjs'

const [mode='pilot',...names]=process.argv.slice(2)
const all=names.length?names:engines
const root=mode==='pilot'?'pilot':'evidence'
const {server,url}=await start()
const now=()=>performance.now()
const round=x=>Math.round(x*1000)/1000
const lots=rows(12000),small=rows(400)
mkdirSync(root,{recursive:true})
const log=(item)=>appendFileSync(`${root}/${mode}.jsonl`,JSON.stringify(item)+'\n')
const msg=e=>e.message?.split('\n')[0].slice(0,160)||String(e).slice(0,120)
function check(v,expected){
  if(JSON.stringify(v)!==JSON.stringify(expected))throw Error(`Mismatch: returned ${v?.length??typeof v}, expected ${expected.length}`)
}
function picture(bytes,t){
  const {data,width,height}=PNG.sync.read(bytes)
  if(width!==1280||height!==720)throw Error(`Size ${width}x${height}`)
  function pixel(x,y,r,g,b){
    let o=(y*width+x)*4
    if([r,g,b].some((c,i)=>Math.abs(c-data[o+i])>12))throw Error(`Colour mismatch at ${x},${y}`)
  }
  pixel(20,20,21,43,56)
  pixel(70+t*48,304,238,101,55)
  pixel(t===9?1100:500,365,20,133,117)
  pixel(t===23?72:1180,236,231,238,236)
}
async function single(key,r){
  let a
  async function test(task,fn,verify,id){
    const begin=now()
    const row={key,r,task,id}
    try{
      const value=await deadline(fn)
      row.ms=round(now()-begin)
      verify?.(value)
      row.ok=true
    }catch(e){row.ms??=round(now()-begin);row.ok=false;row.error=msg(e)}
    if(task==='dom')Object.assign(row,a.mem())
    log(row)
    if(!row.ok||mode==='pilot')console.log(key,task,row.ms,row.mib||'',row.processes||'',row.error||'ok')
    return row
  }
  try{
    const cold=await test('cold',async()=>{a=await launch(key);await a.go(url+'/ping');return a.js(`document.querySelector('p').textContent`)},v=>check(v,'ready'))
    if(!a)throw Error(`Launch failed: ${cold.error}`)
    for(let i=0;i<5;i++){
      let id=(r+i)%5
      await test('book',async()=>{await a.go(`${url}/book/${id}?r=${r}`);return a.js(readBook)},v=>check(v,books[id]),id)
    }
    await test('dom',async()=>{await a.go(url+'/dom');return a.js(readRows)},v=>check(v,lots))
    await test('api',async()=>{
      const until=now()+6500
      await a.go(url+'/api')
      while(!await a.js(`!!document.getElementById('complete')`)){
        if(now()>until)throw Error('No completion marker by 6500 ms')
        await delay(5)
      }
      return a.js(readApi)
    },v=>check(v,apiOutput))
    await test('click',async()=>{await a.go(url+'/interaction');return a.js(click)},v=>check(v,winners))
    await test('png',async()=>{
      await a.go(url+'/visual')
      await a.js(`tick(${r})`)
      return a.shot()
    },bytes=>{
      writeFileSync(`${root}/${key}-${r}.png`,bytes)
      picture(bytes,r)
    })
  }finally{await a?.close()}
}
async function burst(key,n){
  let workers=[]
  const pool=await Promise.allSettled(Array.from({length:n},()=>launch(key)))
  workers=pool.filter(x=>x.status==='fulfilled').map(x=>x.value)
  try{
    if(workers.length!==n)throw pool.find(x=>x.status==='rejected').reason
    const job=async(a,id)=>{
      const start=now()
      try{
        const value=await deadline(async()=>{
          await a.go(`${url}/batch/${id}`)
          return a.js(`[document.querySelector("output").textContent,${readRows}]`)
        })
        check(value,[String(id),small])
        return {id,ok:true,ms:round(now()-start)}
      }catch(e){return {id,ok:false,ms:round(now()-start),error:msg(e)}}
    }
    const warm=await Promise.all(workers.map((a,i)=>job(a,i)))
    if(warm.some(x=>x.ms>4000&&!x.ok))throw Error(JSON.stringify(warm))
    for(let r=0;r<(mode==='pilot'?1:3);r++){
      const start=now()
      const parts=await Promise.all(workers.map(async(a,i)=>{
        const out=[]
        for(let j=0;j<(mode==='pilot'?2:16);j++)out.push(await job(a,10000*r+100*i+j+10))
        return out
      }))
      const ms=round(now()-start),jobs=parts.flat(),valid=jobs.filter(x=>x.ok).length
      console.log(key,n,r,valid,jobs.length,ms,round(1000*valid/ms),jobs.find(x=>!x.ok)?.error||'')
      log({key,n,r,task:'burst',ms,valid,jobs})
      if(!valid&&ms>7000)throw Error('No timely burst results')
    }
  }finally{await Promise.all(workers.map(a=>a.close()))}
}
async function film(key){
  const dir=`${root}/${key}`
  mkdirSync(dir,{recursive:true})
  const a=await launch(key)
  try{
    await a.go(url+'/visual')
    const start=now()
    let frames=[]
    for(let t=0;t<24;t++){
      const s=now()
      const frame={t}
      try{
        await a.js(`tick(${t})`)
        const data=await deadline(a.shot)
        frame.ms=round(now()-s)
        frame.at=round(now()-start)
        writeFileSync(`${dir}/${String(t).padStart(2,'0')}.png`,data)
        picture(data,t)
        frame.ok=true
      }catch(e){
        frame.ms??=round(now()-s)
        frame.error=msg(e)
        frame.ok=false
        if(!frame.at){frames.push(frame);break}
      }
      frames.push(frame)
    }
    const ms=round(now()-start),valid=frames.filter(x=>x.ok).length
    log({key,task:'film',ms,valid,frames})
    console.log(key,valid,ms,frames.find(x=>!x.ok)?.error||'')
  }finally{await a.close()}
}
try{
  for(let r=0;r<(mode==='single'?5:1);r++){
    for(let i=0;i<all.length;i++){
      const key=all[(i+4*r)%all.length]
      console.log(new Date().toISOString(),mode,r,key)
      if(['pilot','single'].includes(mode))await single(key,r)
      if(['pilot','load'].includes(mode))for(let n of (mode==='pilot'?[1]:[1,4]))await burst(key,n)
      if(mode==='film')await film(key)
    }
  }
}finally{server.closeAllConnections();server.close()}
