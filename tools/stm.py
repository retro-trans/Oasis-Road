"""Decode the STM strips (MDEC stills) into contact sheets: python tools/stm.py -> work/ui/sheets/stm_*.png
STM: 'MM', u16 1, u32 size, u32 0x18, u32 data start, u16 w, u16 h, u16 count, ..., u32 offsets[count]"""
import sys,os,glob,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mdec
from PIL import Image,ImageDraw
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); S=os.path.join(R,'work/source/files/DATA/')
def up(p): return p.repeat(2,0).repeat(2,1)
def rgb(p): Y,U,V=p[0],up(p[1]),up(p[2]); return np.clip(np.stack([Y+1.402*V,Y-.3437*U-.7143*V,Y+1.772*U],2),0,255).astype(np.uint8)
def strips(f):
    d=open(f,'rb').read(); _,a=struct.unpack_from('<II',d,8); w,h,n=struct.unpack_from('<3H',d,16); o=struct.unpack_from('<%dI'%n,d,24)
    out=[]
    for i,x in enumerate(o):
        b=d[a+x:]; 
        try: out.append(rgb(mdec.Frame(b[:40000],w,h).image()))
        except Exception as e: out.append(None)
    return w,h,out
def sheet(fs,name,cols):
    ims=[]
    for f in fs:
        w,h,s=strips(f); bad=sum(x is None for x in s); s=[x if x is not None else np.zeros((h,w,3),np.uint8) for x in s]
        if w>=256: im=[np.vstack(s[i:i+5]) for i in range(0,len(s),5)]; im=[np.pad(x,((0,5*h-x.shape[0]),(0,0),(0,0))) for x in im]; im=np.hstack(im)
        else: k=10; im=np.vstack([np.hstack((s+[np.zeros((h,w,3),np.uint8)]*(-len(s)%k))[i:i+k]) for i in range(0,len(s)+(-len(s)%k),k)])
        print(os.path.basename(f),w,h,len(s),'bad',bad); im=Image.fromarray(im); ims.append((os.path.basename(f),im))
    x=y=rh=0; W=max(cols,max(i.width for _,i in ims)); pos=[]
    for n,i in ims:
        if x+i.width>W: x=0; y+=rh; rh=0
        pos.append((x,y)); x+=i.width+4; rh=max(rh,i.height+12)
    o=Image.new('RGB',(W,y+rh)); dr=ImageDraw.Draw(o)
    for (n,i),(x,y) in zip(ims,pos): o.paste(i,(x,y+11)); dr.text((x,y),n,fill=(255,255,0))
    p=os.path.join(R,'work/ui/sheets',name); o.save(p); print(p,o.size)
if __name__=='__main__':
    sheet(sorted(glob.glob(S+'EVENTA/*')),'stm_a.png',3000); sheet(sorted(glob.glob(S+'EVENTB/*')),'stm_b.png',3000)
    sheet(sorted(glob.glob(S+'AREA*/*.STM'))+sorted(glob.glob(S+'PARTY/*.STM')+glob.glob(S+'COMMON/EFFECT/*.STM')),'stm_c.png',1300)
