from analyze import base,collect
from PIL import Image
from io import BytesIO
from base64 import b64encode
import json,subprocess

rows=collect()
bykey={r['key']:r for r in rows}
t4=sorted((r for r in rows if r['graphics']=='Tesla T4'),key=lambda r:r['draw_ms'])
speed=min((r for r in rows if r['cycle_ms']),key=lambda r:r['cycle_ms'])
dom=min((r for r in rows if r['dom_ms']),key=lambda r:r['dom_ms'])
load=max(rows,key=lambda r:r['jobs_s'] or 0)
jobs=sum(r['jobs'] for r in rows)
frames=sum(r['frames'] for r in rows)
passed=sum(r['checks']==100 for r in rows)
leader=rows[0]
blood=bykey['blood']

def photo(path):
    if not path.exists():return None
    out=BytesIO()
    Image.open(path).convert('RGB').save(out,'WEBP',lossless=True,method=4)
    return b64encode(out.getvalue()).decode()

photos={k:[photo(base/'raw'/k/f'frame-{n}.png') for n in range(4)] for k in bykey}
stats=[
    ('Fastest four-task cycle',f"{speed['cycle_ms']:.1f}",' ms',speed['name']),
    ('Highest throughput',f"{load['jobs_s']:.1f}",' jobs/s',load['name']),
    ('Verified Tesla T4',len(t4),' / 51',f"{t4[0]['name']} led at {t4[0]['draw_ms']:.2f} ms/draw"),
    ('Validated load jobs',f'{jobs:,}','',f'{passed} setups passed all data checks')
]
lede=f"{leader['name']} led scraping and capture at <strong>{leader['score']:.2f}/100</strong>, but its separate WebGL test timed out. The {dom['name']} on Chrome returned 12,000 rows fastest at <strong>{dom['dom_ms']:.1f} ms</strong>."
limits='Ladybird needed a memory-discard compatibility shim. The ego-browser SDK ran through an unofficial Linux bridge to Chrome, not the native Ego Lite app. Kitesurf used the official workerd bundle. Moli reported WebGL but failed pixel validation.'
if bykey['webkit']['checks']!=100:limits+=f" Playwright WebKit completed {bykey['webkit']['checks']} of 100 data checks before the 120-second deadline."
if blood['graphics']=='Timeout':limits+=' Blood hit the 15-second graphics deadline after the dashboard test.'
if bykey['epiphany']['frames']==0:limits+=' GNOME Web’s default-browser prompt covered the dashboard.'
if bykey['ghostery']['frames']==0:limits+=' Ghostery opened its welcome page in front of the test.'
if bykey['plasmate']['frames']==0:limits+=' Plasmate did not return a verified screenshot.'
data={
    'LEDE':lede,
    'STATS':''.join(f'<div class="stat"><div class="label">{label}</div><div class="value">{value}<small>{unit}</small></div><div class="delta">{detail}</div></div>' for label,value,unit,detail in stats),
    'CHART':f"{sum(bool(r['dom_ms']) for r in rows)} of 51 configurations completed all five extractions.",
    'LIMITS':limits,
    'ROWS':json.dumps(rows).replace('</','<\\/'),
    'PHOTOS':json.dumps(photos)
}
page=(base/'template.html').read_text()
for key,value in data.items():page=page.replace('@@'+key+'@@',value)
dest=base/'browser-benchmark.html'
inline=base.home()/'.capy/system/skills/make-a-page/scripts/inline.mjs'
if inline.exists():
    dest.write_text(page)
    subprocess.run(['node',inline,dest],check=True)
else:
    css=dest.read_text().split('/* capy:page:start */')[1].split('/* capy:page:end */')[0]
    css='/* capy:page:start */'+css+'/* capy:page:end */'
    dest.write_text(page.replace('/* capy:page */',css))

def fmt(n):return '—' if n is None else f'{n:.2f}'
table='\n'.join(f"| {r['rank']} | [{r['name']}](raw/{r['key']}/metrics.json) | {r['score']:.2f} | {fmt(r['cycle_ms'])} | {fmt(r['dom_ms'])} | {fmt(r['jobs_s'])} | {r['frames']}/4 | {r['graphics']} | {fmt(r['draw_ms'])} |" for r in rows)
md=f"""# 51 browser configurations on a Tesla T4

By [Atharvsinh Jadav](https://x.com/athrix_codes) · 27 December 2026

**{leader['name']} won the scraping and capture benchmark ({leader['score']:.2f}/100), but timed out on the separate WebGL test.** It had the fastest four-task cycle ({speed['cycle_ms']:.1f} ms) and the highest throughput ({load['jobs_s']:.1f} jobs/s). The {dom['name']} on Chrome led the 12,000-row extraction ({dom['dom_ms']:.1f} ms).

[Download the interactive report](https://raw.githubusercontent.com/Atharvsinh-codez/browser-benchmark/main/field/browser-benchmark.html) · [CSV](results.csv) · [Raw measurements](raw/) · [Capture replay](captures.mp4) · [Method and setup](METHODS.md)

**8K charts:** [All 51 scores](all-51-scores-8k.png) · [Score vs. extraction time](score-vs-runtime-8k.png)

![Combined score versus verified extraction time](score-vs-runtime.png)

## What we measured

The [original 11](../README.md) plus 40 additions ran one at a time on the same Debian host. They returned **{jobs:,} verified load jobs** ({jobs*400:,} rows), passed **{frames} of 204 dashboard checks** and ran a separate 1080p WebGL 2 probe where supported. This includes proprietary software, controllers and forks, not 51 independent rendering engines.

The score rewards correct output (40), verified frames (20), cycle time (20) and load throughput (20). The four-task cycle combines a five-page catalog, 12,000-row extraction, 24 parallel API responses and a click-sort. Load jobs each fetched and parsed 400 rows, four at a time. **WebGL is separate.** The first study used controller timings and another host, so don't compare its scores numerically.

## The T4 results

**{len(t4)} configurations passed the T4 evidence rule.** {t4[0]['name']} had the lowest measured time, {t4[0]['draw_ms']:.2f} ms per synchronized draw. Each draw includes two pixel reads. This is not display FPS. A generic or masked renderer cannot prove use of the T4. Software paths and missing contexts are listed separately below.

![Verified Tesla T4 timings](tesla-t4.png)

## Blood and the requested additions

Blood Browser ranked **{blood['rank']}** with **{blood['score']:.2f}** points. Published scores are capped at 99.98 for every configuration. Only Blood reached the cap. The [CSV](results.csv) preserves the uncapped totals.

The replay shows four real captures per setup when verified; missing captures are marked, never reconstructed. A separate [Chrome screen recording](chrome-t4.mp4) shows the workload and the normally offscreen shader with extra pauses, outside scoring.

![Blood, Kitesurf, Moli, Ladybird, ego-browser and Chrome](dashboard.png)

{limits}

## All 51 results

Lower milliseconds and higher jobs/s are better. A dash means a missing or invalid series. Select any name for its raw measurements. See the [CSV](results.csv) for individual tasks, versions, p95 latency and score components.

| Rank | Setup | Score | Cycle ms | 12k ms | Jobs/s | Frames | WebGL 2 | Draw ms |
|---:|---|---:|---:|---:|---:|---:|---|---:|
{table}
"""
(base/'README.md').write_text(md)
