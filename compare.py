from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json, subprocess

rows=json.loads(Path('results.json').read_text())
db={d['key']:d for d in rows}
base=Path('evidence')
def font(n,bold=False):
    return ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-'+('SemiBold' if bold else 'Regular')+'.otf',n)
def encode(path,width,height):
    return subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-r','6','-i','-','-r','24','-an','-vcodec','libx264','-pix_fmt','yuv420p','-crf','17','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)

for d in rows:
    folder=base/d['key']
    if not (folder/'23.png').exists():continue
    proc=encode(folder/'steps.mp4',1280,720)
    for t in range(24):
        proc.stdin.write(Image.open(folder/f'{t:02}.png').convert('RGB').tobytes())
    proc.stdin.close()
    assert proc.wait()==0

v=encode('capture-comparison.mp4',1920,1200)
groups=[['blood','chromium','panda','obscura'],['firefox','webkit','brave','servo'],['puppeteer','agent','plasmate','summary']]
for i,group in enumerate(groups):
    for t in range(24):
        im=Image.new('RGB',(1920,1200),'#f1f2f2')
        draw=ImageDraw.Draw(im)
        draw.text((48,21),'Browser benchmark    /    Screenshot sequence',font=font(32,True),fill='#172a36')
        draw.text((1872,28),f'Group {i+1} of 3      •      Step {t+1:02} of 24      •      Matched playback, not real time',font=font(21),fill='#445665',anchor='ra')
        for j,k in enumerate(group):
            x=48+(j%2)*928
            y=82+(j//2)*558
            if k=='summary':
                draw.text((x,y+155),'What to look for',font=font(34,True),fill='#172a36')
                draw.multiline_text((x,y+220),'The orange line should move one step per frame.\nWe checked its position, the header, a chart bar and\nthe background in each 1280 × 720 capture.\n\nSee the report for measured capture times.',font=font(25),spacing=10,fill='#445665')
                continue
            d=db[k]
            draw.ellipse((x,y+7,x+18,y+25),d['color'])
            draw.text((x+30,y-1),d['name'],font=font(24,True),fill='#172a36')
            draw.text((x+880,y+2),f"{d['frames']} / 24 frames passed",anchor='ra',font=font(21),fill='#445665')
            f=base/k/f'{t:02}.png'
            if f.exists():
                im.paste(Image.open(f).convert('RGB').resize((880,495),Image.Resampling.LANCZOS),(x,y+40))
            else:
                draw.multiline_text((x,y+204),'No capture returned.\nThe page update function was unavailable.',fill='#445665',font=font(26),spacing=10)
        v.stdin.write(im.tobytes())
v.stdin.close()
assert v.wait()==0
