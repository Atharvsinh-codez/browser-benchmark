from pathlib import Path
from collections import Counter
from statistics import median
from math import isclose, sqrt
from PIL import Image
import csv, json, subprocess, re, base64, io

root=Path(__file__).resolve().parent
rows=json.loads((root/'results.json').read_text())
with (root/'results.csv').open() as f:records=list(csv.DictReader(f))
assert len(rows)==len(records)==len(set(r['key'] for r in rows))==51
assert Counter(r['cohort'] for r in rows)=={'Original':11,'Added':40}
assert all(r['rank']==1+sum(x['score']>r['score'] for x in rows) for r in rows)
assert all(a['score']>=b['score'] for a,b in zip(rows,rows[1:]))
html=(root/'browser-benchmark.html').read_text()
assert '@@' not in html
assert json.loads(re.search(r'const rows=(.*?),photos=',html)[1])==rows
images=json.loads(re.search(r',photos=(.*)\n',html)[1])
best=min(r['cycle_ms'] for r in rows if r['cycle_ms'])
peak=max(r['jobs_s'] for r in rows if r['jobs_s'])
for r,c in zip(rows,records):
    assert {k:'' if v is None else str(v) for k,v in r.items()}==c
    p=root/'raw'/r['key']
    d=json.loads((p/'metrics.json').read_text())
    events={(e['task'],e['r'],e.get('w')):e for e in d['events']}
    assert len(events)==len(d['events'])
    summed=[]
    for i in range(5):
        group=[events.get((task,i,None)) for task in ('books','dom','api','click')]
        if all(e and e['ok'] for e in group):summed.append(sum(e['ms'] for e in group))
    if len(summed)==5:assert isclose(median(summed),r['cycle_ms'],abs_tol=.0001)
    else:assert r['cycle_ms'] is None
    waves=[e for e in events.values() if e['task']=='batch' and e['ok']]
    assert r['jobs']==4*len(waves)
    if len(waves)==80:
        assert isclose(320000/sum(e['ms'] for e in waves),r['jobs_s'],abs_tol=.0001)
        assert d['requests']['lot']==320
    else:assert r['jobs_s'] is None
    score=(r['checks']-len(waves))*1.6+len(waves)*.1+5*r['frames']
    if r['cycle_ms']:score+=20*sqrt(best/r['cycle_ms'])
    if r['jobs_s']:score+=20*sqrt(r['jobs_s']/peak)
    assert abs(score-r['uncapped_score'])<=.0051
    assert r['score']==min(99.98,r['uncapped_score'])
    if r['graphics']=='Tesla T4':
        g=d['graphics']
        assert 'Tesla T4' in g['renderer'] and 'NVIDIA' in g['renderer']
        assert len(set(g['samples']))>1 and g['valid']==len(g['samples'])==25
        assert d['afterGL']['mib']>0 and abs(r['draw_ms']-median(g['times'])/8)<.0001
    assert r['frames']==sum(bool(x) for x in images[r['key']])
    for n,b64 in enumerate(images[r['key']]):
        if b64 is None:continue
        im=Image.open(p/f'frame-{n}.png').convert('RGB')
        assert im.size==(660,300) and im.tobytes()==Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGB').tobytes()
        for x,y,rgb in ((49+190*n,133,(236,95,49)),(126,250,(23,137,117)),(420,114,(228,237,235)),(640,0,(21,43,56))):
            assert max(abs(a-b) for a,b in zip(im.getpixel((x,y)),rgb))<12
for f in ('captures.mp4','chrome-t4.mp4'):
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',root/f]))['streams'][0]
    assert stream['codec_name']=='h264' and float(stream['duration'])>8
    print(f,stream['width'],stream['height'],stream['duration'])
print('Verified:',len(rows),'configurations,',sum(r['checks'] for r in rows),'events,',sum(r['jobs'] for r in rows),'load jobs,',sum(r['frames'] for r in rows),'frames')
print(Counter(r['graphics'] for r in rows))
