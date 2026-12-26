import {engines,launch,deadline} from './engines.mjs'
import {start,readRows,rows} from './site.mjs'
import {appendFileSync} from 'node:fs'

const {url,server}=await start()
const now=()=>performance.now()
const round=x=>Math.round(x*1000)/1000
const expected=JSON.stringify(rows(400))
async function check(a,id){
  await a.go(`${url}/batch/${id}`)
  const value=await a.js(`[document.querySelector('output').textContent,${readRows}]`)
  return value[0]===String(id)&&JSON.stringify(value[1])===expected
}
async function soak(key){
  const pool=await Promise.allSettled(Array.from({length:8},()=>launch(key)))
  const workers=pool.filter(x=>x.status==='fulfilled').map(x=>x.value)
  try{
    if(workers.length!==8)throw pool.find(x=>x.status==='rejected').reason
    const warm=await Promise.all(workers.map((a,i)=>deadline(()=>check(a,i))))
    if(!warm.every(Boolean))throw Error(`Invalid warmup ${key}`)
    const before=workers.map(a=>a.mem())
    const start=now()
    const lanes=await Promise.all(workers.map(async(a,i)=>{
      const jobs=[]
      while(now()-start<30000){
        const id=100000*(i+1)+jobs.length
        const s=now(),job={id,at:round(s-start)}
        try{job.ok=await deadline(()=>check(a,id))}
        catch(e){job.ok=false;job.error=e.message.split('\n')[0].slice(0,140)}
        job.ms=round(now()-s)
        jobs.push(job)
        if(jobs.length>=5&&jobs.slice(-5).every(j=>!j.ok))break
      }
      return jobs
    }))
    const ms=round(now()-start),after=workers.map(a=>a.mem()),jobs=lanes.flat(),valid=jobs.filter(x=>x.ok).length
    console.log(key,ms,valid,jobs.length,round(valid*1000/ms))
    appendFileSync('evidence/soak.jsonl',JSON.stringify({key,ms,before,after,valid,jobs})+'\n')
  }finally{await Promise.all(workers.map(a=>a.close()))}
}
try{
  for(let key of process.argv.length>2?process.argv.slice(2):engines){
    console.log(new Date().toISOString(),key)
    await soak(key)
  }
}finally{server.closeAllConnections();server.close()}
