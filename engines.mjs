import {chromium,firefox,webkit} from 'playwright'
import puppeteer from 'puppeteer-core'
import shell from '@sparticuz/chromium'
import {execFile,spawn} from 'node:child_process'
import {readFileSync,readdirSync,unlinkSync} from 'node:fs'
import {promisify} from 'node:util'
import {setTimeout as delay} from 'node:timers/promises'
import {resolve} from 'node:path'
import {randomUUID} from 'node:crypto'

const exec=promisify(execFile)
const chrome=await shell.executablePath()
const cli=resolve('node_modules/agent-browser/bin/agent-browser-linux-x64')
const viewport={width:1280,height:720}
const servers={
  blood:[resolve('node_modules/@context-dot-dev/blood-browser-linux-x64/bin/blood-browser'),'serve','--cdp'],
  panda:[resolve('node_modules/@lightpanda/browser-linux-x64/lightpanda'),'serve'],
  plasmate:['/tmp/plasmate','serve','--protocol','cdp'],
  obscura:['/tmp/ob/obscura','serve','--allow-private-network']
}
export const engines=['blood','chromium','panda','firefox','agent','obscura','brave','webkit','puppeteer','servo','plasmate']
let port=19040
export async function deadline(fn,ms=10000){
  let t
  try{return await Promise.race([fn(),new Promise((_,reject)=>{t=setTimeout(()=>reject(Error('deadline '+ms+' ms')),ms)})])}
  finally{clearTimeout(t)}
}
function memory(tag){
  let kib=0,processes=0
  const tree=new Map(),group=new Set()
  for(let pid of readdirSync('/proc').filter(v=>/^\d+$/.test(v))){
    try{
      const parent=readFileSync(`/proc/${pid}/status`,'utf8').match(/^PPid:\s+(\d+)/m)[1]
      if(!tree.has(parent))tree.set(parent,[])
      tree.get(parent).push(pid)
      if(readFileSync(`/proc/${pid}/environ`).includes(`RELAY_MARK=${tag}\0`))group.add(pid)
    }catch{}
  }
  for(const pid of group)for(const child of tree.get(pid)||[])group.add(child)
  for(const pid of group){
    try{
      kib+=Number(readFileSync(`/proc/${pid}/smaps_rollup`,'utf8').match(/^Pss:\s+(\d+)/m)[1])
      processes++
    }catch{}
  }
  return {mib:kib/1024,processes}
}
export async function launch(key){
  const tag='lab'+randomUUID().slice(0,8)
  const env={HOME:process.env.HOME,PATH:process.env.PATH,LANG:'en_US.UTF-8',RELAY_MARK:tag,LIGHTPANDA_DISABLE_TELEMETRY:'true',AGENT_BROWSER_SESSION:tag,AGENT_BROWSER_EXECUTABLE_PATH:chrome,AGENT_BROWSER_ARGS:'--no-sandbox',AGENT_BROWSER_DEFAULT_TIMEOUT:'7000',AGENT_BROWSER_IDLE_TIMEOUT_MS:'90000'}
  const mem=()=>memory(tag)
  if(key==='agent'){
    async function call(...args){
      const {stdout}=await exec(cli,['--json',...args],{env,timeout:9000,maxBuffer:8000000})
      const out=JSON.parse(stdout)
      if(!out.success)throw Error(out.error)
      return out.data.result
    }
    const close=()=>call('close').catch(()=>{})
    try{
      await call('open','about:blank')
      await call('set','viewport','1280','720')
      return {mem,close,go:url=>call('open',url),js:s=>call('eval',s),shot:async()=>{
        const path=`/tmp/${tag}.png`
        await call('screenshot',path)
        const png=readFileSync(path)
        unlinkSync(path)
        return png
      }}
    }catch(e){await close();throw e}
  }
  let b,proc,p
  const close=async()=>{
    if(b)await deadline(()=>b.close(),2500).catch(()=>{})
    if(proc){proc.kill();await delay(35);if(proc.exitCode===null && !proc.signalCode)proc.kill('SIGKILL')}
  }
  try{
    if(key==='servo'){
      const n=port++,endpoint=`http://127.0.0.1:${n}`
      proc=spawn('/tmp/servo/servoshell',['--headless','--window-size=1280x720','--screen-size=1280x720','--webdriver',String(n),'about:blank'],{env:{...env,DISPLAY:process.env.DISPLAY,XAUTHORITY:process.env.XAUTHORITY},stdio:'ignore'})
      const call=async(path,body)=>{
        const res=await fetch(endpoint+path,{method:body?'POST':'GET',body:JSON.stringify(body),headers:{'Content-Type':'application/json'},signal:AbortSignal.timeout(7000)})
        const {value}=await res.json()
        if(!res.ok)throw Error(value?.message||`webdriver ${res.status}`)
        return value
      }
      for(let i=0;i<400;i++){
        if(proc.exitCode!==null)throw Error(`Servo exited ${proc.exitCode}`)
        try{await call('/status');break}catch{await delay(5)}
      }
      const session='/session/'+(await call('/session',{capabilities:{}})).sessionId
      return {mem,close,go:url=>call(session+'/url',{url}),js:s=>call(session+'/execute/sync',{script:`return ${s}`,args:[]}),shot:async()=>Buffer.from(await call(session+'/screenshot'),'base64')}
    }
    if(servers[key]){
      const [path,...args]=servers[key]
      const n=port++
      if(key==='plasmate')env.TOKIO_WORKER_THREADS='1'
      proc=spawn(path,[...args,'--port',String(n)],{env,stdio:'ignore'})
      const endpoint=`http://127.0.0.1:${n}`
      for(let i=0;i<200;i++){
        if(proc.exitCode!==null)throw Error(`server exited ${proc.exitCode}`)
        try{const v=await fetch(endpoint+'/json/version');await v.text();break}catch{await delay(5)}
      }
      if(key==='plasmate'){
        b=await puppeteer.connect({browserWSEndpoint:`ws://127.0.0.1:${n}/`,defaultViewport:null,protocolTimeout:4000})
      }else b=await chromium.connectOverCDP(endpoint,{timeout:5000})
    }else if(key==='puppeteer'){
      b=await puppeteer.launch({env,executablePath:chrome,headless:'shell',args:['--no-sandbox'],defaultViewport:viewport})
    }else{
      let executablePath=key==='brave'?'/tmp/brave/opt/brave.com/brave/brave':key==='chromium'?chrome:undefined
      b=await ({firefox,webkit}[key]||chromium).launch({env,executablePath,timeout:9000})
    }
    p=await deadline(()=>b.newPage({viewport,deviceScaleFactor:1}),6000)
    p.setDefaultTimeout(7000)
    return {mem,close,go:url=>p.goto(url,{waitUntil:'load',timeout:7000}),js:s=>p.evaluate(s),shot:async()=>Buffer.from(await p.screenshot({type:'png',timeout:6000}))}
  }catch(e){await close();throw e}
}
