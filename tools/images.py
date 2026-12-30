"""English versions of the text drawn into images.
python tools/images.py            -> work/ui/images_preview.png (before / after)
build.py calls apply(files).      Lettering: hand-made strokes (logo) and Noto Sans JP (SIL OFL)."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tim
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); SRC=os.path.join(R,'work/source/files/DATA/')
CACHE=os.path.join(R,'work/emulator/imgcache')
def font(name,size,weight):
    f=ImageFont.truetype('C:/Windows/Fonts/'+name,size)
    try: f.set_variation_by_axes([weight])
    except Exception: pass
    return f
# ---------------------------------------------------------------- logo: tapered strokes (x0,y0,w0,x1,y1,w1) in a 20x32 box
S={'O':(23,[(3,4,3,2,28,7),(1,28,6,21,25,3),(20,27,7,19,3,3),(21,5,6,2,3,2)]),
   'A':(23,[(12,0,2,1,31,8),(11,1,3,22,31,8),(4,20,3,20,18,6)]),
   'S':(20,[(19,4,8,3,6,2),(3,3,3,4,16,7),(2,13,4,18,17,6),(17,14,6,16,29,4),(18,27,3,0,30,9)]),
   'I':(9,[(5,1,9,4,31,5)]),
   'R':(22,[(4,2,4,4,31,8),(1,3,3,20,4,6),(19,3,6,16,16,4),(18,15,5,3,17,3),(8,16,3,21,31,8)]),
   'D':(22,[(4,2,4,4,30,8),(1,3,3,16,5,6),(15,3,5,20,16,6),(20,14,6,14,28,5),(16,27,5,1,30,5)])}
def logo(w,h):
    """8x supersampled mask of OASIS ROAD, returned as coverage 0..1 of size w x h (letters fill the box)"""
    k=8; total=sum(S[c][0]+3 for c in 'OASISROAD')+9; im=Image.new('L',(total*k,33*k)); d=ImageDraw.Draw(im); x=1
    for n,c in enumerate('OASIS ROAD'):
        if c==' ': x+=9; continue
        for x0,y0,w0,x1,y1,w1 in S[c][1]:
            y0=min(y0,31.5); dx,dy=x1-x0,y1-y0; l=(dx*dx+dy*dy)**.5; nx,ny=-dy/l/2,dx/l/2
            d.polygon([((x+a)*k,(b+.5)*k) for a,b in((x0+nx*w0,y0+ny*w0),(x1+nx*w1,y1+ny*w1),(x1-nx*w1,y1-ny*w1),(x0-nx*w0,y0-ny*w0))],fill=255)
        x+=S[c][0]+3
    return np.asarray(im.resize((w,h),Image.LANCZOS),float)/255
def inpaint(img,mask,p=4):
    """exemplar fill: copies the best matching 9x9 patch, border first"""
    img=img.astype(float).copy(); mask=mask.copy(); H,W=mask.shape
    src=np.lib.stride_tricks.sliding_window_view(np.pad(mask,p,constant_values=True),(2*p+1,2*p+1)).any((2,3))
    ys,xs=np.where(~src); keep=slice(None,None,max(1,len(ys)//6000)); ys,xs=ys[keep],xs[keep]
    pad=np.pad(img,((p,p),(p,p),(0,0)),'edge'); P=np.lib.stride_tricks.sliding_window_view(pad,(2*p+1,2*p+1),axis=(0,1))[ys,xs].transpose(0,2,3,1).copy()
    while mask.any():
        known=np.pad((~mask).astype(float),p); K=np.lib.stride_tricks.sliding_window_view(known,(2*p+1,2*p+1)).sum((2,3))
        K=np.where(mask,K,-1); y,x=np.unravel_index(K.argmax(),K.shape)
        t=np.pad(img,((p,p),(p,p),(0,0)),'edge')[y:y+2*p+1,x:x+2*p+1]; w=known[y:y+2*p+1,x:x+2*p+1]
        b=P[((P-t)**2*w[None,:,:,None]).sum((1,2,3)).argmin()]
        for j in range(-p,p+1):
            for i in range(-p,p+1):
                if 0<=y+j<H and 0<=x+i<W and mask[y+j,x+i]: img[y+j,x+i]=b[j+p,i+p]; mask[y+j,x+i]=False
    return img
def dilate(m,r): return np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1)))>0
def relogo(rgb,box,bottom):
    """replace the katakana logo inside box=(x,y,w,h); nothing below row `bottom` is touched"""
    a=rgb.astype(float); x,y,w,h=box; dark=np.zeros(a.shape[:2],bool)
    reg=a[y:y+h,x:x+w]; dark[y:y+h,x:x+w]=(np.abs(reg-np.array([40,66,74])).max(2)<34)
    m=dilate(dark,3); m[bottom:]=False; ys=slice(max(0,y-2),min(a.shape[0],bottom+30))
    out=a.copy(); out[ys]=inpaint(a[ys],m[ys]); c=np.zeros(a.shape[:2]); c[y+1:y+h-1,x+2:x+w-2]=logo(w-4,h-2)
    rim=dilate(c>.35,2)|dilate(c>.05,1); rim[bottom+1:]=False
    out[rim]=[238,230,205]; c=c[...,None]; return out*(1-c)+np.array([38,64,72])*c
# ---------------------------------------------------------------- text helpers
def text(lines,w,h,size,weight=700,name='NotoSansJP-VF.ttf',sx=None,gap=0):
    """centred lines -> coverage w x h; every line is squeezed to fit the width"""
    k=4; im=Image.new('L',(w*k,h*k)); f=[font(name,s*k,weight) for s in size]; H=sum(size)*k+gap*k*(len(lines)-1); y=(h*k-H)//2
    for t,g,s in zip(lines,f,size):
        l,tp,r,b=g.getbbox(t); g2=Image.new('L',(r-l+8,s*k*2)); ImageDraw.Draw(g2).text((4-l,0),t,font=g,fill=255)
        W=min(int(g2.width*(sx or 1)),w*k); g2=g2.resize((W,g2.height),Image.LANCZOS); a,dc=g.getmetrics()
        im.paste(255,((w*k-W)//2,y+s*k//2-(a-int(.36*s*k))),g2); y+=s*k+gap*k
    return np.asarray(im.resize((w,h),Image.LANCZOS),float)/255
def glow(c,r,gain): return np.clip(np.asarray(Image.fromarray((c*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),float)/255*gain,0,1)
# ---------------------------------------------------------------- area cards
CARDS=[(['Around','Ilavrita'],[22,30],(40,150,170)),(['The Ramyakan','Road'],[22,28],(30,190,150)),(['The Land of','Daitya'],[20,34],(200,150,40)),(['Tropical','Bharata'],[20,34],(235,110,20)),
 (["Vritra\u2019s",'Back'],[28,30],(20,170,90)),(['Uttarakhand','at Twilight'],[24,22],(215,150,20)),(['Trailokya,','Realm of Heaven'],[28,18],(40,170,245)),(['Training','Area'],[28,30],(200,110,40))]
def rgb15(p): p=p.astype(np.uint16)>>3; return p[...,0]|p[...,1]<<5|p[...,2]<<10
def card(d,i):
    t=list(tim.tims(bytes(d)))[1]; pal=np.array(t[4][0],np.uint16); ix=np.frombuffer(t[5],np.uint8).reshape(64,128)
    col=np.stack([(pal&31)<<3,(pal>>5&31)<<3,(pal>>10&31)<<3],1).astype(float)[ix]; lines,size,tint=CARDS[i]
    # backdrop: the original glow without its lettering (bright, unsaturated pixels)
    m=dilate(col.min(2)>95,3); bg=col.copy(); w=(~m).astype(float); num=np.stack([glow(np.where(m,0,col[...,k])/255,7,1) for k in range(3)],2); den=glow(w,7,1)[...,None]
    fill=num/np.maximum(den,.15)*255*.7; soft=glow(m.astype(float),2.5,1.3)[...,None]; bg=np.asarray(Image.fromarray(np.clip(np.where(m[...,None],fill,bg),0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)),float)*soft+np.where(m[...,None],fill,bg)*(1-soft)
    c=text(lines,124,62,size,800); c=np.pad(c,((1,1),(2,2))); g=np.maximum(glow(c,3,1.5),glow(c,1.2,1.3))[...,None]
    im=np.clip(bg*(1-.5*g)+np.array(tint)*g*1.0,0,255); im=im*(1-c[...,None])+255*c[...,None]
    q=Image.fromarray(im.astype(np.uint8)).quantize(255,dither=0); P=np.array(q.getpalette()[:765]).reshape(-1,3); I=np.asarray(q)
    v=rgb15(P); black=v==0; v=np.where(black,0,v|0x8000).astype('<u2'); v=np.pad(v,(0,256-len(v)))
    pos=t[7]-12; clut=pos-512; struct.pack_into('<256H',d,clut,*v.tolist()); d[t[7]:t[7]+8192]=I.tobytes()
# ---------------------------------------------------------------- 4bpp sheets: index 0 clear, 1 white ... 15 dark
def put4(d,n,x,y,w,h,cov,halo=None):
    t=list(tim.tims(bytes(d)))[n]; b=np.frombuffer(t[5],np.uint8).reshape(t[2],t[1]*2); px=np.empty((t[2],t[1]*4),np.uint8); px[:,::2]=b&15; px[:,1::2]=b>>4
    v=np.maximum(cov,halo) if halo is not None else cov; k=np.where(v<.06,0,np.clip(np.round(15-14*v),1,15)); px[y:y+h,x:x+w]=k
    d[t[7]:t[7]+t[1]*2*t[2]]=(px[:,::2]|px[:,1::2]<<4).astype(np.uint8).tobytes()
def win(d):
    c=np.zeros((24,128)); c[1:22,1:127]=logo(126,21); put4(d,0,56,184,128,24,np.clip(c*1.2,0,1))
    for x,t in((56,'BATTLE'),(104,'START'),(152,'OVER')):
        w=48 if x<152 else 44; put4(d,0,x,208,w,24,np.pad(text([t],w-2,24,[17],600),((0,0),(1,1))))
def maprata(d):
    c=np.pad(text(['First Strike'],88,33,[18],800),((0,0),(4,4))); put4(d,0,33,126,96,33,c,glow(c,2,1.4)*.75)
    put4(d,0,136,240,80,16,np.pad(text(['Congrats!'],78,16,[15],600),((0,0),(1,1))))
def title(d):
    t=list(tim.tims(bytes(d)))[0]; pal=np.array(t[4][0]); P=np.stack([(pal&31)<<3,(pal>>5&31)<<3,(pal>>10&31)<<3],1).astype(float); ix=np.frombuffer(t[5],np.uint8).reshape(208,304)
    new=relogo(P[ix],(0,0,272,42),40); ch=np.abs(new-P[ix]).max(2)>0; out=ix.copy(); out[ch]=((new[ch][:,None]-P[None])**2).sum(2).argmin(1); d[t[7]:t[7]+304*208]=out.tobytes()
def post(d):
    t=list(tim.tims(bytes(d)))[0]; v=np.frombuffer(t[5],'<u2').reshape(240,320); a=np.stack([(v&31)<<3,(v>>5&31)<<3,(v>>10&31)<<3],2).astype(float)
    new=relogo(a,(0,159,287,39),195); ch=np.abs(new-a).max(2)>0; out=v.copy(); out[ch]=rgb15(np.clip(new,0,255))[ch]|(v[ch]&0x8000); d[t[7]:t[7]+320*240*2]=out.astype('<u2').tobytes()
JOBS={'COMMON/WIN.TIM':win,'COMMON/MAPRATA.MRG':maprata,'COMMON/TITLE.TIM':title,'COMMON/POST.TIM':post}
for _i in range(8): JOBS['AREA%d/MAP%d.MRG'%(_i,_i)]=lambda d,i=_i: card(d,i)
def make(f):
    """converted file, cached until this script changes"""
    os.makedirs(CACHE,exist_ok=True); c=os.path.join(CACHE,f.replace('/','_')); me=os.path.abspath(__file__)
    if os.path.exists(c) and os.path.getmtime(c)>os.path.getmtime(me): return open(c,'rb').read()
    s=open(SRC+f,'rb').read(); d=bytearray(s); JOBS[f](d); assert len(d)==len(s); open(c,'wb').write(d); return bytes(d)
def apply(files):
    for f in JOBS: files['DATA/'+f]=make(f)
    print('%d images redrawn'%len(JOBS))
if __name__=='__main__':
    s=Image.new('RGB',(1290,1240),(60,0,60))
    for k in(0,1):
        rd=(lambda f:open(SRC+f,'rb').read()) if k==0 else make; g=lambda f,n: tim.image(list(tim.tims(rd(f)))[n]).convert('RGB'); X=k*645
        for i in range(8): s.paste(g('AREA%d/MAP%d.MRG'%(i,i),1).resize((158,79),0),(X+i%4*160,i//4*81))
        s.paste(g('COMMON/TITLE.TIM',0).crop((0,0,304,100)).resize((608,200),0),(X,170)); s.paste(g('COMMON/POST.TIM',0).crop((0,120,320,240)).resize((640,240),0),(X,375))
        s.paste(g('COMMON/WIN.TIM',0).crop((40,180,200,250)).resize((640,280),0),(X,620)); s.paste(g('COMMON/MAPRATA.MRG',0).crop((0,122,160,166)).resize((640,176),0),(X,905)); s.paste(g('COMMON/MAPRATA.MRG',0).crop((120,232,256,256)).resize((544,96),0),(X,1085))
    s.save(os.path.join(R,'work/ui/images_preview.png'))
