"""Draw the boxes of work/ui/ui_elements.json on their screenshots:  python tools/label_ui.py   -> work/ui/labelled/<screen>.png (x3)
Coordinates are pixels of the 320x240 picture."""
import json,os
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../work/ui'); O=os.path.join(R,'labelled'); os.makedirs(O,exist_ok=True)
f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',13); C=['#ff3b30','#00c7ff','#ffd60a','#30d158','#ff9f0a','#bf5af2']
for s in json.load(open(os.path.join(R,'ui_elements.json'),encoding='utf-8')):
    p=os.path.join(R,'screens',s['screen']+'.png')
    if not os.path.exists(p): print('no screenshot',s['screen']); continue
    im=Image.open(p).convert('RGB').resize((960,720),0); d=ImageDraw.Draw(im)
    for i,e in enumerate(s['elements']):
        x,y,w,h=(v*3 for v in e['box']); c=C[i%len(C)]; d.rectangle((x,y,x+w,y+h),outline=c,width=2); t='%s (%d,%d %dx%d)'%(e['id'],*e['box'])
        l=d.textlength(t,f); tx=min(x,958-l); ty=y-17 if y>18 else y+h+2; d.rectangle((tx,ty,tx+l+3,ty+16),fill='black'); d.text((tx+2,ty),t,c,f)
    im.save(os.path.join(O,s['screen']+'.png'))
print('->',O)
