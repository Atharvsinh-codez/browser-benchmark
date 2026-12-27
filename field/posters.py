from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from math import log2,hypot
from pathlib import Path
import json
base=Path(__file__).resolve().parent
rows=json.loads((base/'results.json').read_text())
assert len(rows)==51 and rows[0]['score']==99.98
lookup={r['key']:r for r in rows}
ink='#142835'; muted='#506371';hot='#d53d26';teal='#087a72'
colors={'Tesla T4':teal,'Software':'#8752AB','Unattributed':'#386AB9'}
other='#81919f'
S=3.2
@lru_cache
def font(n,style):
    file='truetype/liberation/LiberationSerif-Regular.ttf' if style=='serif' else f'opentype/inter/Inter-{style}.otf'
    return ImageFont.truetype('/usr/share/fonts/'+file,round(n*S))
def text(x,y,msg,n=26,c=ink,style='Regular',anchor='lm'):
    f=font(n,style)
    pos=(round(x*S),round(y*S))
    a,b,u,v=d.textbbox(pos,msg,font=f,anchor=anchor)
    assert 0<=a<u<im.width and 0<=b<v<im.height,msg
    d.text(pos,msg,font=f,anchor=anchor,fill=c)
def line(x,y,u,v,c='#dce3e6',w=1.5):
    d.line([x*S,y*S,u*S,v*S],c,round(w*S))
def box(x,y,u,v,c):
    d.rectangle((x*S,y*S,u*S,v*S),c)
def dot(x,y,c,r=14,outline=2.6):
    d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),c,'white',round(outline*S))
def save(name):
    im.save(base/(name+'-8k.png'),dpi=(300,300))
def page(title,subtitle):
    global im,d
    im=Image.new('RGB',(7680,4320),'white');d=ImageDraw.Draw(im)
    text(79,80,title,68,ink,'serif')
    text(82,156,subtitle,30,muted)
    text(2316,78,'27 December 2026',28,muted,anchor='rm')
    line(82,1263,2318,1263)
    text(82,1305,'Atharvsinh Jadav',26,ink,'SemiBold')
    text(2318,1305,'Scraping, interaction, accuracy, capture and throughput. Scores capped at 99.98. WebGL excluded.',24,muted,anchor='rm')
page('Browser benchmark: score vs. extraction time','51 configurations on one Tesla T4 host. Median time to fetch and extract 12,000 rows across five rounds. Higher and farther left is better.')
for x,(name,c) in zip([94,417,870,1359,1835],[('Verified T4',teal),('Software WebGL',colors['Software']),('Renderer unconfirmed',colors['Unattributed']),('No valid WebGL result',other),('Blood Browser (GL timeout)',hot)]):
    dot(x,237,c);text(x+25,237,name,26)
X=lambda ms:152+432*log2(ms/32)
Y=lambda score:1114-(score-50)*15.6
box(152,334,1232,724,'#e9f6e7');box(1232,724,2312,1114,'#f5f7f8')
for s in range(50,101,10):
    y=Y(s);line(152,y,2312,y);text(128,y,str(s),25,muted,anchor='rm')
for i in range(6):
    x=X(32*2**i);line(x,1114,x,1125,muted);text(x,1154,f'{32*2**i:,}',25,muted,anchor='mm')
text(152,298,'Score / 100',24,muted,'Medium')
text(82,1213,'50 of 51 completed all five extractions',23,muted)
text(1210,1213,'Extraction time in milliseconds (log scale)',29,ink,'Medium','mm')
text(2318,1213,'Dotted line: Pareto frontier',23,muted,anchor='rm')
pts={r['key']:(X(r['dom_ms']),Y(r['score'])) for r in rows if r['dom_ms']}
front=[]
for k in sorted(pts,key=lambda k:pts[k]):
    if not front or pts[k][1]<pts[front[-1]][1]:front.append(k)
for a,b in zip(front,front[1:]):
    x,y=pts[a];u,v=pts[b];n=max(1,round(hypot(x-u,y-v)/13))
    for i in range(n):dot(x+(u-x)*i/n,y+(v-y)*i/n,ink,3,0)
labels={
 'blood':(665,334),'ego':(436,540),'camoucat':(550,419),'ardia':(482,474),
 'chromium':(531,606),'chrome':(755,425),'lady':(805,483),
 'firefox':(837,558),'servo':(1127,609),'obscura':(1348,548),
 'inbrowse':(1493,603),'basilisk':(1815,548),'palemoon':(1960,649),
 'panda':(865,792),'moli':(1696,687),'kite':(1911,732),
 'epiphany':(951,972),'ghostery':(1675,970),'plasmate':(2038,1061)}
for k,(u,v) in labels.items():
    x,y=pts[k];side=1 if u>x else -1
    if abs(v-y)>12:line(x,y,u-side*10,v,'#84949b',1.7)
    r=lookup[k]
    text(u,v,f"{r['name']} ({r['score']:.2f})",30 if k=='blood' else 26,hot if k=='blood' else ink,'SemiBold' if k=='blood' else 'Medium','lm' if side==1 else 'rm')
for k in sorted(pts,key=lambda k:k in labels):
    x,y=pts[k];dot(x,y,hot if k=='blood' else colors.get(lookup[k]['graphics'],other),18 if k=='blood' else 12.5)
save('score-vs-runtime')
page('Browser benchmark: all 51 scores','Five rounds on one NVIDIA Tesla T4 host. Blood Browser led the combined score, processing 340.3 load jobs per second.')
for i in range(3):
    x=82+i*760
    for dx,s in [(0,'Rank'),(92,'Configuration'),(700,'Score / 100')]:
        text(x+dx,249,s,23,muted,'Medium','rm' if dx==700 else 'lm')
    line(x,281,x+700,281,ink,2)
    for j,r in enumerate(rows[i*17:i*17+17]):
        y=315+j*55.5; c=hot if r['key']=='blood' else ink
        text(x+53,y,str(r['rank']),25,muted,'Medium','rm')
        text(x+92,y,r['name'],27,c,'SemiBold' if c==hot else 'Medium')
        box(x+418,y-6,x+580,y+6,'#edf1f1')
        box(x+418,y-6,x+418+1.62*r['score'],y+6,hot if c==hot else teal)
        text(x+700,y,f"{r['score']:.2f}",28,c,'SemiBold','rm')
        if j<16:line(x,y+28,x+700,y+28,'#e1e7e9',1)
save('all-51-scores')
