from pathlib import Path
from PIL import Image
import io,base64,json
data=json.loads(Path('results.json').read_text())
def image(k):
    path=Path(f'evidence/{k}-3.png')
    if not path.exists():return ''
    b=io.BytesIO()
    Image.open(path).convert('RGB').save(b,'WEBP',quality=88)
    return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
observations=[json.loads(line) for line in Path('evidence/single.jsonl').read_text().splitlines()]
for d in data:
    d['shot']=image(d['key'])
    d['repeats']=[x['ms'] if x['ok'] else None for x in observations if x['key']==d['key'] and x['task']=='dom']
html=Path('template.html').read_text().replace('__ROWS__',json.dumps(data,separators=(',',':')))
Path('browser-benchmark.html').write_text(html)
