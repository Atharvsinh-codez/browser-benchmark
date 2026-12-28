import {chromium,firefox,webkit} from 'playwright'
import shell from '@sparticuz/chromium'
import puppeteer from 'puppeteer-core'
import {createInterface} from 'node:readline'
import {spawn,execFile} from 'node:child_process'
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {resolve} from 'node:path'
import {setTimeout as sleep} from 'node:timers/promises'
import {promisify} from 'node:util'
import {randomUUID} from 'node:crypto'
const exec=promisify(execFile)
const releases=JSON.parse(readFileSync('field/releases.json'))
const root=resolve('lab')
const blink={brave:'brave/opt/brave.com/brave/brave','helium-linux':'helium-linux/opt/helium/helium',gx:'gx/usr/lib/x86_64-linux-gnu/opera-gx-stable/opera'}
const gecko={floorp:'floorp/usr/lib/floorp/floorp',zen:'zen/zen/zen',Mercury:'Mercury/usr/lib/mercury/mercury',camoucat:'camoucat/camoucat',librewolf:'librewolf/librewolf/librewolf',waterfox:'waterfox/waterfox/waterfox'}
const gpu=['--enable-gpu','--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface']
const port=19671
const services={
  blood:['node_modules/@context-dot-dev/blood-browser-linux-x64/bin/blood-browser','serve','--cdp'],
  panda:['../node_modules/@lightpanda/browser-linux-x64/lightpanda','serve'],
  moli:['moli/moli-v1.1.36-x86_64-unknown-linux-gnu/moli','serve','--layout','--resource'],
  obscura:['obscura/obscura','serve','--allow-private-network'],
  inbrowse:['inbrowse/inbrowse','serve','--allow-private-network'],
  plasmate:['downloads/plasmate-x86_64-linux','serve','--protocol','cdp'],
  kite:['kitefull/entrypoint.sh']
}
const desktop={
  epiphany:['epiphany','--incognito-mode'],falkon:['falkon'],konqueror:['konqueror'],
  surf:['surf'],luakit:['luakit'],qute:['qutebrowser','--temp-basedir'],
  vimb:['vimb'],morph:['morph-browser'],
  lady:[root+'/lady/squashfs-root/AppRun','--temporary-profile'],servo:[root+'/servo/servo/servoshell'],
}
async function waitFor(url){
  for(let i=0;i<180;i++){
    try{const r=await fetch(url,{signal:AbortSignal.timeout(500)});await r.text();return}catch{await sleep(25)}
  }
  throw Error('Control endpoint unavailable')
}
export async function launch(key,url,ctrl){
  let b,p,child
  const env={...process.env,LIGHTPANDA_DISABLE_TELEMETRY:'true',QTWEBENGINE_DISABLE_SANDBOX:'1',QTWEBENGINE_CHROMIUM_FLAGS:'--disable-dev-shm-usage',WEBKIT_DISABLE_DMABUF_RENDERER:'1'}
  const src=releases[key]
  const start=(cmd,args,opts={})=>{
    child=spawn(cmd,args,{env,stdio:['ignore','inherit','inherit'],...opts})
    child.on('error',e=>console.error(e.message))
    child.on('exit',code=>{if(code)console.error('exit',code)})
  }
  ctrl.close=async()=>{if(b)await b.close().catch(()=>{});child?.kill()}
  const viewport={width:1280,height:720}
  if(key==='ego'){
    const epath=root+'/ego/package/ego-linux/bin/ego-browser.mjs'
    env.EGO_LINUX_CHROME=root+'/chrome/opt/google/chrome/chrome'
    env.EGO_LINUX_PROFILE=env.HOME+'/profile'
    const call=script=>new Promise((done,fail)=>{
      const c=execFile('node',[epath,'--headless'],{env,timeout:18000,maxBuffer:4000000},(e,out,err)=>{if(e)console.error(out.slice(-500),err.slice(-1000));e?fail(e):done(out)})
      c.stdin.end(`const task=await createTaskSpace('field');const page=task.page('p1');${script}`)
    })
    ctrl.close=()=>exec('node',[epath,'--stop'],{env,timeout:4000}).catch(()=>{})
    ctrl.shot=async()=>{
      const port=readFileSync(env.EGO_LINUX_PROFILE+'/DevToolsActivePort','utf8').split('\n')[0]
      b??=await chromium.connectOverCDP(`http://127.0.0.1:${port}`,{timeout:3000})
      return b.contexts()[0].pages().find(x=>x.url()===url).screenshot({timeout:3000})
    }
    await call(`await page.goto('${url}'); console.log(await page.evaluate(()=>document.title))`)
    return
  }
  if(key==='agent'){
    const cmd=resolve('node_modules/@agent-browser/cli-linux-x64-gnu/bin/agent-browser')
    env.AGENT_BROWSER_SESSION='lab'+randomUUID().slice(0,10)
    env.AGENT_BROWSER_EXECUTABLE_PATH=await shell.executablePath()
    env.AGENT_BROWSER_ARGS=['--no-sandbox',...gpu].join(',')
    const call=(...args)=>exec(cmd,args,{env,timeout:15000})
    ctrl.close=()=>call('close').catch(()=>{})
    ctrl.shot=async()=>{const f=resolve(env.HOME,'snap.png');await call('screenshot',f);return readFileSync(f)}
    await call('open',url)
    return
  }
  if(gecko[key]||desktop[key]||src?.kind==='gecko'){
    const path=gecko[key]|| (src?.kind==='gecko'?key+'/'+src.executable:null)
    const [cmd,...args]=path?[resolve(root,path),'-no-remote','-profile',env.HOME]:desktop[key]
    if(path){
      writeFileSync(env.HOME+'/user.js',['browser.shell.checkDefaultBrowser','browser.startup.firstrunSkipsHomepage','browser.aboutwelcome.enabled','browser.tabs.warnOnClose','datareporting.policy.dataSubmissionEnabled','app.update.auto','browser.startup.homepage_override.mstone'].map(k=>`user_pref("${k}",${k.endsWith('mstone')?'"ignore"':'false'});`).join('\n'))
    }
    ctrl.screen=true
    if(key==='lady'&&existsSync(root+'/discard.so'))env.LD_PRELOAD=root+'/discard.so'
    start(cmd,[...args,url])
    return
  }
  if(key==='lumen'){
    const fixture=new URL(url)
    if(fixture.protocol!=='http:'||fixture.hostname!=='127.0.0.1'||!fixture.port)throw Error('Expected the loopback fixture')
    start(resolve(root,'lumen/lumen'),['--loopback','--console','--stderr','--random','--tcp','0='+fixture.host,'--','serve'],{stdio:['ignore','pipe','inherit']})
    // Lumen picks a free loopback port and writes its CDP URL to stdout.
    const lines=createInterface({input:child.stdout})
    const endpoint=await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(Error('Lumen startup timed out')),5000)
      lines.once('line',resolve)
      lines.once('close',()=>reject(Error('Lumen closed before advertising CDP')))
      child.once('error',reject)
      lines.once('close',()=>clearTimeout(timer))
    }).finally(()=>lines.close())
    if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(endpoint))throw Error('Invalid Lumen endpoint')
    await waitFor(endpoint+'/json/version')
    b=await chromium.connectOverCDP(endpoint,{timeout:5000})
    p=await b.newPage({viewport})
  }else if(services[key]){
    const [cmd,...args]=services[key]
    if(key==='kite')Object.assign(env,{KITESURF_HOST:'127.0.0.1',KITESURF_PORT:String(port),KITESURF_NATIVE_EVAL:'1',KITESURF_VERSION:'2026.12.7',KITESURF_ALLOW_PRIVATE_NETWORK:'1'})
    else args.push('--port',String(port))
    if(key==='plasmate')env.TOKIO_WORKER_THREADS='1'
    start(resolve(root,cmd),args,{cwd:resolve(root,key==='kite'?'kitefull':'.')})
    const base=`http://127.0.0.1:${port}`
    await waitFor(base+(key==='kite'?'/health':'/json/version'))
    if(key==='plasmate'){
      b=await puppeteer.connect({browserWSEndpoint:`ws://127.0.0.1:${port}/`,defaultViewport:null,protocolTimeout:1500})
      p=await b.newPage()
    }else{
      b=await chromium.connectOverCDP(key==='kite'?`ws://127.0.0.1:${port}/devtools/browser`:base,{timeout:5000})
      p=key==='kite'?await b.contexts()[0].newPage():await b.newPage({viewport})
    }
  }else if(key==='puppeteer'){
    b=await puppeteer.launch({env,headless:'shell',executablePath:await shell.executablePath(),args:['--no-sandbox',...gpu],defaultViewport:viewport})
    p=await b.newPage()
  }else if(['webkit','firefox'].includes(key)){
    b=await ({webkit,firefox}[key]).launch({env,headless:true,timeout:10000})
    p=await b.newPage({viewport})
  }else{
    const exe=key==='chromium'?await shell.executablePath():resolve(root,blink[key]||key+'/'+src.executable)
    if(!existsSync(exe))throw Error('Missing executable: '+exe)
    b=await chromium.launch({env,headless:true,executablePath:exe,args:[...gpu,...src?.args||[]],timeout:10000})
    p=await b.newPage({viewport})
  }
  ctrl.shot=async()=>Buffer.from(await p.screenshot({type:'png',timeout:3000}))
  await p.goto(url,{waitUntil:'domcontentloaded',timeout:20000})
}
