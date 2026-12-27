from pathlib import Path
from statistics import median
from math import sqrt, isfinite, ceil
from datetime import datetime
import json, csv

base=Path(__file__).resolve().parent
keys=(base/'order.txt').read_text().split()
original='blood chromium panda firefox agent obscura brave webkit puppeteer servo plasmate'.split()
names=dict(zip(keys,[
    'Zen','Ardia','Opera GX','agent-browser','Firefox','Thorium','Cloudflare Kitesurf','Ghostery','Lightpanda',
    'Yandex','qutebrowser','Floorp','Ladybird','Morph','Waterfox','Vimb','Ungoogled Chromium',
    'LibreWolf','Brave','Inbrowse','surf','Servo','Vivaldi','Moli','Obscura','Luakit','Alacrium',
    'Chromium shell','Puppeteer','Falkon','Compass','WebKit','Blood Browser','Basilisk','Opera','SRWare Iron',
    'Naver Whale','Helium','GNOME Web','Pale Moon','Mercury','FireDragon','Cromite','Edge','BrowserOS',
    'ego-browser SDK','Slimjet','Plasmate','Konqueror','Camoucat','Chrome'
],strict=True))
versions={k:v['version'] for k,v in json.loads((base/'releases.json').read_text()).items()}
versions.update(agent='0.45.1 / shell 158',firefox='162.0.1',kite='2026.12.7',panda='1.0.11',
                qute='3.4.0-1',morph='1.1.2+dfsg-3',vimb='3.7.0+git20240706-1+b1',
                surf='2.1+git20250419-1',luakit='1:2.4.0-1',chromium='158.0.1',
                puppeteer='26.3.0 / shell 158',falkon='25.04.1-1',webkit='27.2',blood='0.1.5',
                epiphany='48.5-0+deb13u1',ego='98d33c9 / Chrome 159',konqueror='4:25.04.0-1')
tasks=['books','dom','api','click','batch']
plan=[(task,r,w) for r in range(5) for task in tasks for w in (range(16) if task=='batch' else [None])]
def analyze(k,d):
    assert d['key']==k and d['rounds']==5 and d['waves']==16 and d['elapsed']>0
    events=d['events']
    assert [(e['task'],e['r'],e.get('w')) for e in events]==plan[:len(events)],k
    assert all(0<e['ms']<=d['elapsed'] for e in events)
    frames=d['frames']
    assert [f['t'] for f in frames]==list(range(len(frames))) and len(frames)<=4
    for f in frames:
        assert f['ok']==(base/'raw'/k/f"frame-{f['t']}.png").exists()
    passed=sum(f['ok'] for f in frames)
    times={t:[e['ms'] for e in events if e['task']==t and e['ok']] for t in tasks}
    ok=sum(map(len,times.values()))
    if ok==100:
        assert d['requests']==dict(catalog=25,rows=5,api=120,lot=320),(k,d['requests'])
    latency=median(sum(times[t][i] for t in tasks[:-1]) for i in range(5)) if all(len(times[t])==5 for t in tasks[:-1]) else None
    rate=320000/sum(times['batch']) if len(times['batch'])==80 else None
    g=d.get('graphics',{})
    renderer=g.get('renderer','')
    gl=g.get('times',[])
    pixels=g.get('valid')==25 and len(g['samples'])==25 and len(set(g['samples']))==g['unique']>1
    valid=pixels and len(gl)==3 and all(isfinite(n) and n>0 for n in gl)
    if not valid:status='Invalid' if renderer else ('Timeout' if 'deadline' in g.get('error','') else ('No WebGL 2' if g.get('error')=='No WebGL 2 context' else 'Not verified'))
    elif 'Tesla T4' in renderer and 'NVIDIA' in renderer and (d.get('afterGL') or {}).get('mib',0)>0:status='Tesla T4'
    elif any(tag in renderer.lower() for tag in ['swiftshader','llvmpipe','softpipe']):status='Software'
    else:status='Unattributed'
    ready=d.get('launchMs')
    if ready and ready+sum(e['ms'] for e in events)>d['elapsed']+1:
        ready=None
    return dict(key=k,name=names[k],version=versions[k],cohort='Original' if k in original else 'Added',
                score=0,checks=ok,frames=passed,launch_ms=ready,cycle_ms=latency,
                **{t+'_ms':median(times[t]) if len(times[t])==5 else None for t in tasks[:-1]},
                jobs=len(times['batch'])*4,jobs_s=rate,wave_p95_ms=sorted(times['batch'])[ceil(.95*80)-1] if rate else None,
                graphics=status,draw_ms=median(gl)/8 if valid else None,renderer=renderer,
                pixel_checks=g.get('valid'),unique_samples=g.get('unique'),device_mib=(d.get('afterGL') or {}).get('mib'),
                outcome=d.get('error') or d.get('launchError') or g.get('error',''),correctness=sum(8*len(times[t])/(80 if t=='batch' else 5) for t in tasks),
                visual=5*passed)

def collect():
    assert len(set(keys))==len(keys)==51 and set(original)<=set(keys)==set(versions)
    rows=[]
    end=0
    for k in keys:
        d=json.loads((base/'raw'/k/'metrics.json').read_text())
        start=datetime.fromisoformat(d['started'].replace('Z','+00:00')).timestamp()
        assert start>=end,(k,start,end)
        end=start+d['elapsed']/1000
        rows.append(analyze(k,d))
    best=min(r['cycle_ms'] for r in rows if r['cycle_ms'])
    peak=max(r['jobs_s'] for r in rows if r['jobs_s'])
    for r in rows:
        r['latency']=20*sqrt(best/r['cycle_ms']) if r['cycle_ms'] else 0
        r['load']=20*sqrt(r['jobs_s']/peak) if r['jobs_s'] else 0
        r['uncapped_score']=round(sum(r[c] for c in ('correctness','visual','latency','load')),2)
        r['score']=min(99.98,r['uncapped_score'])
        for k,v in r.items():
            if isinstance(v,float):r[k]=round(v,4)
    rows.sort(key=lambda r:-r['score'])
    for i,r in enumerate(rows,1):
        r['rank']=rows[i-2]['rank'] if i>1 and rows[i-2]['score']==r['score'] else i
    return rows

if __name__=='__main__':
    rows=collect()
    with (base/'results.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    (base/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
    for r in rows:
        print(r['rank'],r['name'],r['score'],r['checks'],r['frames'],r['dom_ms'],r['jobs_s'],r['graphics'],r['draw_ms'])
