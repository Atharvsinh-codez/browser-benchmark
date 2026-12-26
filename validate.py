from PIL import Image
from pathlib import Path
import json
base=Path('evidence')
def validate(name,t):
    im=Image.open(name).convert('RGB')
    if im.size!=(1280,720): return False
    for x,y,target in [(20,20,(21,43,56)),(70+t*48,304,(238,101,55)),(1100 if t==9 else 500,365,(20,133,117)),(72 if t==23 else 1180,236,(231,238,236))]:
        if max(abs(a-b) for a,b in zip(im.getpixel((x,y)),target))>12:return False
    return True

for line in (base/'single.jsonl').read_text().splitlines():
    obs=json.loads(line)
    if obs['task']=='png':
        path=base/f"{obs['key']}-{obs['r']}.png"
        assert obs['ok']==(path.exists() and validate(path,obs['r']))
with (base/'validated.jsonl').open('w') as fp:
    for line in (base/'film.jsonl').read_text().splitlines():
        obs=json.loads(line)
        for frame in obs['frames']:
            t=frame['t']
            path=base/obs['key']/f'{t:02}.png'
            ok=path.exists() and validate(path,t)
            if ok!=frame['ok']:
                print(obs['key'],t,frame['error'], '=>',ok)
                frame['ok']=ok
                if ok:frame.pop('error')
        obs['valid']=sum(f['ok'] for f in obs['frames'])
        fp.write(json.dumps(obs)+'\n')
