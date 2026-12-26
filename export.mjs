import {chromium} from 'playwright'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'
import {readFileSync} from 'node:fs'
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/local/bin/chromium'})
try{
  const p=await browser.newPage({viewport:{width:1600,height:900},deviceScaleFactor:1.5,colorScheme:'light'})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
  await p.goto(pathToFileURL(resolve('browser-benchmark.html')).href)
  for(const k of ['rank','tasks','load','repeats','visual','points']){
    await p.click('#views-'+k)
    assert.equal(await p.locator('#grid tbody tr').count(),11)
    console.log(k,(await p.locator('#grid tbody tr').first().innerText()).replaceAll('\t',' '))
  }
  for(const btn of await p.locator('#comparisons button').all()){
    await btn.click()
    await p.locator('#other').evaluate(i=>i.decode())
    assert.equal(await p.locator('#other').evaluate(i=>i.naturalWidth),1280)
  }
  assert.equal(await p.locator('#stress tbody tr').count(),11)
  assert.equal(await p.locator('#plot .point').count(),11)
  await p.locator('[data-id=obscura] circle').hover()
  assert.match(await p.innerText('#readout'),/Obscura/)
  await p.mouse.move(0,0)
  for(const width of [390,768,1280,1600]){
    await p.setViewportSize({width,height:900})
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  }
  assert.deepEqual(errors,[])
  await p.evaluate(()=>{
    document.body.replaceChildren(document.querySelector('#plot'))
    scrollTo(0,0)
  })
  await p.locator('#plot').screenshot({path:'score-vs-runtime.png'})
  const rows=JSON.parse(readFileSync('results.json','utf8'))
  const segments=[['coverage','Task checks / 60','#197967'],['loadPoints','Throughput / 25','#4179ca'],['ramPoints','Memory / 15','#d59739']]
  const bars=rows.map((row,i)=>{
    const y=227+i*56
    let x=310
    const parts=segments.map(([field,,color])=>{
      const w=row[field]*11.5
      const rect=`<rect x="${x}" y="${y}" width="${w}" height="30" fill="${color}"/>`
      x+=w
      return rect
    }).join('')
    return `<text x="56" y="${y+23}">${i+1}</text><text x="110" y="${y+23}">${row.name}</text>${parts}<text x="${x+15}" y="${y+23}" font-weight="600">${row.score.toFixed(2)}</text>`
  }).join('')
  await p.setContent(`<style>body{margin:0}svg{font:21px Inter,Arial,sans-serif;fill:#202128}</style>
  <svg width="1600" height="900" xmlns="http://www.w3.org/2000/svg">
  <text x="56" y="75" style="font:46px Georgia,serif">Browser benchmark: where the points came from</text>
  <text x="56" y="118" fill="#626268">Each bar adds up to the score out of 100. Only verified pages count toward throughput.</text>
  ${segments.map(([,name,c],i)=>`<rect x="${56+i*265}" y="161" width="20" height="20" fill="${c}"/><text x="${88+i*265}" y="179">${name}</text>`).join('')}
  <text x="1544" y="179" text-anchor="end" fill="#626268">26 December 2026</text>
  ${bars}
  <text x="56" y="869" fill="#626268" font-size="18">Source: results.json. Throughput uses four workers. Memory is measured after extracting 12,000 rows.</text></svg>`)
  await p.locator('svg').screenshot({path:'score-breakdown.png'})
}finally{await browser.close()}
