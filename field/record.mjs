import {createServer} from 'node:http'
import {execFileSync} from 'node:child_process'
import {resolve} from 'node:path'
import {setTimeout as delay} from 'node:timers/promises'
import {chromium} from 'playwright'
import {documentBody,resource,expected,checkBatch} from './fixture.mjs'
import assert from 'node:assert/strict'

const doc=documentBody(1,16).replace('canvas.width=1920',`
  canvas.style.cssText='position:fixed;inset:0;width:100vw;height:100vh'
  document.body.appendChild(canvas)
  canvas.width=1920`).replace('function graphics()', 'async function graphics()')
  .replace('draw(0)',`draw(0)
  for(let j=0;j<75;j++){
    draw(j)
    await new Promise(r=>setTimeout(r,40))
  }
  samples.length=0
  valid=0
  draw(0)`)
let complete,failed
const done=new Promise((yes,no)=>{complete=yes;failed=no})
const server=createServer(async(req,res)=>{
  const path=req.url.split('?')[0]
  res.setHeader('cache-control','no-store')
  if(!path.startsWith('/return/')){
    res.setHeader('content-type',path.startsWith('/api/')?'application/json':'text/html; charset=utf-8')
    return res.end(path==='/'?doc:resource(path)||'')
  }
  try{
    let body=''
    req.setEncoding('utf8')
    for await(const data of req)body+=data
    const v=JSON.parse(body)
    const [,,name,r,w]=path.split('/')
    if(name==='batch')assert(checkBatch(v,+r,+w))
    else if(name==='graphics'){
      assert.match(v.renderer,/Tesla T4/)
      assert.equal(v.valid,25)
      console.log(v.renderer,v.valid,v.unique)
    }else if(name==='done')complete()
    else if(name!=='ready'&&name!=='frame')assert.deepEqual(v,expected[name])
    await delay(name==='batch'?15:name==='frame'?650:1050)
    res.end('ok')
  }catch(e){res.end('error');failed(e)}
})
await new Promise(r=>server.listen(0,'127.0.0.1',r))
const size={width:1280,height:720}
const b=await chromium.launch({executablePath:resolve('lab/chrome/opt/google/chrome/chrome'),args:['--enable-gpu','--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface']})
const context=await b.newContext({viewport:size,recordVideo:{dir:'replay',size}})
const page=await context.newPage()
const video=await page.video().path()
try{
  await page.goto(`http://127.0.0.1:${server.address().port}/`)
  await done
}finally{
  await context.close()
  await b.close()
  server.close()
}
execFileSync('ffmpeg',['-loglevel','error','-y','-i',video,'-pix_fmt','yuv420p','-vcodec','libx264','-crf','18','-movflags','+faststart','replay/chrome-t4.mp4'])
