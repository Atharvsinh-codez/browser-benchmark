import json, csv, math, statistics as st
from pathlib import Path

base=Path('evidence')
def load(mode):
    return [json.loads(line) for line in (base/f'{mode}.jsonl').read_text().splitlines()]

singles=load('single')
bursts=load('load')
films=load('validated')
soaks=load('soak') if (base/'soak.jsonl').exists() else []
meta={
    'blood':('Blood Browser','0.1.1','Playwright CDP','context-dot-dev/blood-browser','#e44436'),
    'chromium':('Chromium','158.0.8127.0','Playwright, headless shell','chromium/chromium','#277ae5'),
    'panda':('Lightpanda','1.0.11','Playwright CDP','lightpanda-io/browser','#ed812a'),
    'firefox':('Firefox','162.0.1','Playwright build 1589','mozilla-firefox/firefox','#9955b7'),
    'agent':('agent-browser','0.45.1','CLI, Chromium 158','vercel-labs/agent-browser','#119b68'),
    'obscura':('Obscura','0.2.9','Playwright CDP','h4ckf0r0day/obscura','#14848a'),
    'brave':('Brave','1.101.68','Playwright, Chromium 159','brave/brave-browser','#c77a61'),
    'webkit':('WebKit','27.2','Playwright build 2413','WebKit/WebKit','#66667c'),
    'puppeteer':('Puppeteer','26.3.0','Chromium 158 shell','puppeteer/puppeteer','#4a9960'),
    'servo':('Servo','0.9.0','WebDriver HTTP','servo/servo','#ac7b1d'),
    'plasmate':('Plasmate','0.5.1','Puppeteer CDP','plasmate-labs/plasmate','#405169')
}
def quant(data,field='ms',p=None):
    values=sorted(x[field] for x in data if x.get('ok',True))
    if not values: return None
    return values[math.ceil(len(values)*p)-1] if p else st.median(values)

out=[]
for key,(name,version,driver,repo,color) in meta.items():
    d=dict(key=key,name=name,version=version,driver=driver,repo=repo,color=color)
    tasks={k:[x for x in singles if x['key']==key and x['task']==k] for k in ('cold','book','dom','api','click','png')}
    coverage=0
    for k,items in tasks.items():
        assert len(items)==(25 if k=='book' else 5)
        assert len({(x['r'],x.get('id')) for x in items})==len(items)
        d[k]=quant(items)
        d[k+'Pass']=sum(i['ok'] for i in items)
        if k!='cold':coverage+=10*d[k+'Pass']/len(items)
    d['bookP95']=quant(tasks['book'],p=.95)
    d['memory']=quant(tasks['dom'],'mib')
    assert d['memory'] and all(x['processes']>0 for x in tasks['dom'])
    for n in [1,4]:
        trials=[x for x in bursts if x['key']==key and x['n']==n]
        assert {x['r'] for x in trials}=={0,1,2} and len(trials)==3
        jobs=[job for x in trials for job in x['jobs']]
        assert len(jobs)==n*48 and len({x['id'] for x in jobs})==len(jobs)
        assert all(sum(j['ok'] for j in x['jobs'])==x['valid'] for x in trials)
        speeds=[x['valid']*1000/x['ms'] for x in trials]
        d[f'rate{n}']=st.median(speeds)
        d[f'low{n}']=min(speeds)
        d[f'high{n}']=max(speeds)
        d[f'valid{n}']=sum(x['ok'] for x in jobs)
        d[f'p50w{n}']=quant(jobs)
        d[f'p95w{n}']=quant(jobs,p=.95)
    film,=[f for f in films if f['key']==key]
    d['frames']=film['valid']
    d['filmMs']=film['ms'] if len(film['frames'])==24 else None
    d['frameMs']=quant(film['frames'])
    d['coverage']=coverage+10*film['valid']/24
    for soak in soaks:
        if soak['key']!=key: continue
        jobs=soak['jobs']
        assert len({x['id'] for x in jobs})==len(jobs)
        assert soak['valid']==sum(j['ok'] for j in jobs)
        d.update(valid8=soak['valid'],jobs8=len(jobs),rate8=1000*soak['valid']/soak['ms'],
                 p50w8=quant(jobs),p95w8=quant(jobs,p=.95),
                 pre8=sum(x['mib'] for x in soak['before']),post8=sum(x['mib'] for x in soak['after']))
    out.append(d)
for d in out:
    d['loadPoints']=25*d['rate4']/max(x['rate4'] for x in out)
    d['ramPoints']=15*min(x['memory'] for x in out)/d['memory']
    d['score']=sum(d[x] for x in ('coverage','loadPoints','ramPoints'))
out.sort(key=lambda d:-d['score'])
with open('results.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]))
    w.writeheader()
    for d in out:
        print(d['name'],*(round(d[k],2) if d[k]!=None else '-' for k in ('score','book','dom','api','click','png','memory','rate1','rate4','p95w4','frames')))
        w.writerow({k:round(v,4) if isinstance(v,float) else v for k,v in d.items()})
Path('results.json').write_text(json.dumps(out,indent=2))
