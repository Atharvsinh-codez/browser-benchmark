from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from math import log2, floor, ceil, hypot
from tempfile import TemporaryDirectory
import subprocess as sp
import json

base=Path(__file__).resolve().parent
rows=json.loads((base/'results.json').read_text())
lookup={r['key']:r for r in rows}
ink='#172833'
muted='#506371'
colors={'Tesla T4':'#047970','Software':'#8853AD','Unattributed':'#386AB9'}
other='#8896a1'
hot='#df432a'
@lru_cache
def font(n,style='Regular'):
    file='truetype/liberation/LiberationSerif-Regular.ttf' if style=='serif' else f'opentype/inter/Inter-{style}.otf'
    return ImageFont.truetype('/usr/share/fonts/'+file,n)

def text(x,y,msg,size=26,color=ink,style='Regular',anchor='lm'):
    draw.text((x,y),msg,fill=color,font=font(size,style),anchor=anchor)

def dot(x,y,c,r=14):
    draw.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='white',width=3)

def scatter():
    text(82,92,'Browser benchmark: score vs. extraction time',69,ink,'serif')
    text(84,166,'Median time to fetch and extract 12,000 rows across five rounds on one Tesla T4 host. Higher and farther left is better.',30,muted)
    text(2310,90,'27 December 2026',28,muted,anchor='rm')
    for x,(name,c) in zip([96,402,828,1300,1800],[('Verified T4',colors['Tesla T4']),('Software WebGL',colors['Software']),('Renderer unconfirmed',colors['Unattributed']),('No valid WebGL result',other),('Blood Browser (GL timeout)',hot)]):
        dot(x,247,c)
        text(x+26,247,name,26)
    series=[r for r in rows if r['dom_ms']]
    left,right,top,bottom=164,2310,330,1142
    lo=floor(log2(min(r['dom_ms'] for r in series)))
    hi=ceil(log2(max(r['dom_ms'] for r in series)))
    minscore=floor(min(r['score'] for r in series)/10)*10
    X=lambda x:left+(log2(x)-lo)/(hi-lo)*(right-left)
    Y=lambda y:bottom-(y-minscore)/(100-minscore)*(bottom-top)
    draw.rectangle((left,top,(left+right)/2,(top+bottom)/2),'#e9f6e7')
    draw.rectangle(((left+right)/2,(top+bottom)/2,right,bottom),'#f5f7f8')
    for s in range(minscore,101,10):
        y=Y(s)
        draw.line((left,y,right,y),'#dbe3e3',2)
        text(left-23,y,str(s),24,muted,anchor='rm')
    for i in range(lo,hi+1):
        x=X(2**i)
        draw.line((x,bottom,x,bottom+10),muted,2)
        text(x,bottom+38,f'{2**i:,}',24,muted,anchor='mm')
    text(left,300,'Score / 100',24,muted,'Medium')
    text(1250,1238,'12,000 rows in milliseconds  (log scale, lower is better)',29,ink,'Medium','mm')
    text(84,1310,'Atharvsinh Jadav',24,muted,'Medium')
    text(2310,1310,f'{len(series)} of 51 completed all five extractions. Dotted line: Pareto frontier. Scores capped at 99.98. WebGL excluded.',24,muted,anchor='rm')
    pts={r['key']:(X(r['dom_ms']),Y(r['score'])) for r in series}
    frontier=[]
    for r in sorted(series,key=lambda a:(a['dom_ms'],-a['score'])):
        if not frontier or r['score']>lookup[frontier[-1]]['score']:frontier.append(r['key'])
    for a,b in zip(frontier,frontier[1:]):
        x,y=pts[a];u,v=pts[b]
        n=max(1,round(hypot(x-u,y-v)/14))
        for i in range(n):dot(x+(u-x)*i/n,y+(v-y)*i/n,ink,5)
    labels=[]
    priority=['blood','lady','kite','moli','ego','chrome','panda','chromium','firefox','servo','brave','plasmate','obscura','webkit']
    for k in dict.fromkeys(priority+frontier+[r['key'] for r in series[:5]]+['zen','falkon','palemoon','ghostery','epiphany','camoucat']):
        if k not in pts:continue
        x,y=pts[k];row=lookup[k]
        s=f"{row['name']} ({row['score']:.2f})"
        w=font(25,'Medium').getlength(s)+14
        if k=='blood':
            text(x+30,y,s,25,hot,'Medium')
            labels.append((x+30,x+30+w,y))
            continue
        options=[]
        for shift in range(-300,301,15):
            for side in (1,-1):
                for gap in [24,54,94,160,240]:
                    a=x+gap if side>0 else x-gap-w
                    b=y+shift
                    if a<left or a+w>right or b<top+20 or b>bottom-20:continue
                    if any(a-15<j and a+w+15>i and abs(b-v)<42 for i,j,v in labels):continue
                    if any(a-19<u<a+w+19 and abs(b-v)<35 for u,v in pts.values()):continue
                    options.append((hypot(gap,shift),a,b,side))
        if not options:continue
        dist,a,b,side=min(options)
        if dist>150 and k not in priority:continue
        labels.append((a,a+w,b))
        if dist>30:draw.line((x,y,a if side>0 else a+w,b),'#879492',2)
        text(a+7,b,s,25,ink,'Medium')
    for k,(x,y) in reversed(list(pts.items())):
        dot(x,y,hot if k=='blood' else colors.get(lookup[k]['graphics'],other),17 if k=='blood' else 13)
    image.save(base/'score-vs-runtime.png')

def gpu():
    data=sorted((r for r in rows if r['graphics']=='Tesla T4'),key=lambda r:r['draw_ms'])
    text(82,90,'Which browsers used the Tesla T4?',68,ink,'serif')
    text(85,165,f'{len(data)} configurations identified the T4 and passed 25 pixel checks. The bars show synchronized WebGL 2 time, not display FPS.',29,muted)
    text(85,241,'Milliseconds per 1080p draw with two pixel reads, lower is better',28,ink,'Medium')
    width=680
    split=ceil(len(data)/2)
    for i,r in enumerate(data):
        x=84+1155*(i//split)
        y=338+865/max(1,split-1)*(i%split)
        text(x,y,r['name'],25)
        end=x+295+width*r['draw_ms']/data[-1]['draw_ms']
        draw.rectangle((x+295,y-14,end,y+14),colors['Tesla T4'] if i==0 else '#83b8af')
        text(end+16,y,f"{r['draw_ms']:.2f}",25,ink,'Medium')
    text(85,1306,'Median of three sets of eight draws after warm-up. Small differences may reflect clock precision or run order.',26,muted)
    text(2310,1306,'Atharvsinh Jadav',25,muted,anchor='rm')
    image.save(base/'tesla-t4.png')

def replay():
    focus=['blood','kite','moli','lady','ego','chrome']
    order=focus+[r['key'] for r in rows if r['key'] not in focus]
    with TemporaryDirectory() as tmp:
        for i in range(ceil(len(order)/6)*4):
            image=Image.new('RGB',(1920,1080),'white')
            global draw
            draw=ImageDraw.Draw(image)
            text(62,65,'Browser capture comparison',52,ink,'serif')
            text(1850,68,f'Sample {i%4+1} / 4',28,muted,anchor='rm')
            for j,k in enumerate(order[i//4*6:i//4*6+6]):
                x=62+610*(j%3);y=168+412*(j//3)
                r=lookup[k]
                text(x,y,r['name'],28,ink,'SemiBold')
                text(x+565,y,f"{r['frames']}/4 verified",21,muted,anchor='rm')
                file=base/'raw'/k/f'frame-{i%4}.png'
                if file.exists():image.paste(Image.open(file).resize((565,257),Image.Resampling.LANCZOS),(x,y+42))
                else:
                    draw.rectangle((x,y+42,x+565,y+299),outline='#cdd6d8',width=2)
                    text(x+282,y+166,'No verified frame',26,muted,anchor='mm')
            text(62,1018,'Cropped captures at equal intervals. Playback speed does not measure browser speed.',25,muted)
            text(1850,1018,'Atharvsinh Jadav',24,muted,anchor='rm')
            image.save(f'{tmp}/{i:02}.png')
            if i==1:image.save(base/'dashboard.png')
        sp.run(['ffmpeg','-loglevel','error','-y','-framerate','5/4','-i',tmp+'/%02d.png','-vf','fps=25','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',base/'captures.mp4'],check=True)

for figure in scatter,gpu,replay:
    image=Image.new('RGB',(2400,1350),'white')
    draw=ImageDraw.Draw(image)
    figure()
