import {chromium} from 'playwright'
import shell from '@sparticuz/chromium'
import {start,readBook,books,readRows,rows,readApi,apiOutput,click,winners} from './site.mjs'
import {setTimeout as delay} from 'node:timers/promises'
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {unlinkSync} from 'node:fs'

const {server,url}=await start()
const size={width:1280,height:720}
const b=await chromium.launch({executablePath:await shell.executablePath()})
const c=await b.newContext({viewport:size,recordVideo:{dir:'evidence',size}})
const p=await c.newPage()
const result=await p.video().path()
async function show(path,expression,expected){
  await p.goto(`${url}/${path}`)
  if(path==='api')await p.waitForSelector('#complete')
  if(path==='interaction')await delay(900)
  assert.deepEqual(await p.evaluate(expression),expected)
  await delay(700)
  await p.evaluate('window.scrollTo({top:1200,behavior:"smooth"})')
  await delay(1100)
}
try{
  await show('book/0',readBook,books[0])
  await show('dom',readRows,rows(12000))
  await show('api',readApi,apiOutput)
  await show('interaction',click,winners)
  await p.goto(url+'/visual')
  for(let i=0;i<24;i++){
    await p.evaluate(`tick(${i})`)
    await delay(160)
  }
  await delay(400)
}finally{
  await c.close()
  await b.close()
  server.close()
}
execFileSync('ffmpeg',['-loglevel','error','-y','-i',result,'-pix_fmt','yuv420p','-vcodec','libx264','-crf','18','-movflags','+faststart','chromium-replay.mp4'])
unlinkSync(result)
