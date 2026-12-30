"""Replace the Japanese text in the movies: logo in OP.STR, 'The End' in END0-5.STR.
python tools/movie_text.py          make the new sectors, check them, write work/ui/movies_preview.png
Only picture blocks touched by the text are re-encoded; all other bits, sound and sector layout stay as they are."""
import sys,os,json,struct,pickle,hashlib,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mdec, images
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
R=images.R; AV=os.path.join(R,'work/source/av/'); CACHE=os.path.join(images.CACHE,'movies.pkl')
def up(p): return p.repeat(2,0).repeat(2,1)
def rgb(p): Y,U,V=p[0],up(p[1]),up(p[2]); return np.clip(np.stack([Y+1.402*V,Y-.3437*U-.7143*V,Y+1.772*U],2),0,255)
def yuv(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; h=lambda x:x.reshape(80,2,152,2).mean((1,3))
    return .299*r+.587*g+.114*b, h(-.1687*r-.3313*g+.5*b), h(.5*r-.4187*g-.0813*b)
def new_logo(T,C):
    t,c=rgb(T),rgb(C); x,y,w,h=4,45,260,36; bottom=81; dark=np.zeros(t.shape[:2],bool)
    reg=t[y:bottom,x:x+w]; dark[y:bottom,x:x+w]=(np.abs(reg-np.array([40,66,74])).max(2)<40)&(np.abs(reg-c[y:bottom,x:x+w]).max(2)>20)
    m=images.dilate(dark,3); m[bottom:]=False; m[:y-3]=False; out=t.copy(); out[m]=c[m]
    k=np.zeros(t.shape[:2]); k[y+1:y+h-1,x+2:x+w-2]=images.logo(w-4,h-2)
    rim=images.dilate(k>.35,2)|images.dilate(k>.05,1); rim[bottom:]=False; out[rim]=[238,230,205]
    k=k[...,None]; return out*(1-k)+np.array([38,64,72])*k
def new_end(T,C):
    k=4; f=images.font('NotoSansJP-VF.ttf',16*k,400); im=Image.new('L',(304*k,160*k)); d=ImageDraw.Draw(im); l,_,r,_=f.getbbox('The End')
    d.text((296*k-r,155*k),'The End',font=f,fill=255,anchor='ls'); c=np.asarray(im.resize((304,160),Image.LANCZOS),float)[...,None]/255
    return rgb(C)*(1-c)+np.array([250.,250,250])*c
JOB={'op':(290,312,range(262,313),new_logo),'end':(800,700,range(712,870),new_end)}
def load(m):
    d=open(AV+m+'.str','rb').read(); return d,{n-1:L for n,L in mdec.frames(d).items()}
def remake(a):
    raw,D,T,C=a; LIM=len(raw)          # frames have 8 or 9 sectors of 2016 bytes
    fr=mdec.Frame(raw); px=fr.image(); F=px[0]; area=np.abs(T[0]-C[0])>12
    A=np.stack([(T[0]-C[0])[area],C[0][area]],1); g,s=np.linalg.lstsq(A,F[area],rcond=None)[0]
    if g<.02: return None,g,s,0
    for drop in (0,.1,.2,.3,.35,.4,.45,.5,.6,.7,.8):
        new={}
        for m in range(len(fr.blk)):
            x,y=m//10*16,m%10*16; X,Y=x//2,y//2; pl=None; mb=list(fr.blk[m])
            t=[(D[2],Y,X),(D[1],Y,X),(D[0],y,x),(D[0],y,x+8),(D[0],y+8,x),(D[0],y+8,x+8)]
            for k,(P,j,i) in enumerate(t):
                e=P[j:j+8,i:i+8]*g
                if np.abs(e).max()>1.5:
                    pl=pl or fr.planes(m); mb[k]=fr.quant(pl[k]+e,drop); new[m]=mb
        if not new: return None,g,s,0
        b,n=fr.encode(new); b=mdec.unbits(b+'1'*10); size=(8+len(b)+3)//4*4
        if size<=LIM: break
    else: raise SystemExit('frame does not fit: %d'%size)
    assert size<=LIM; cnt=((n+1)//2+31)//32*32; out=struct.pack('<4H',cnt,0x3800,fr.q,3)+b; chk=mdec.Frame(out); assert chk.ncode==n
    return out.ljust(LIM,b'\0'),g,s,drop
def build():
    """-> {movie: {sector index: 2048 bytes}}"""
    key=hashlib.sha1(b''.join(open(os.path.join(R,'tools',n),'rb').read() for n in('movie_text.py','mdec.py','images.py'))).hexdigest()
    if os.path.exists(CACHE):
        c=pickle.load(open(CACHE,'rb'))
        if c['key']==key: return c['out']
    out={}; seen={}; view=[]
    with ProcessPoolExecutor(6) as ex:
        for m in ['op']+['end%d'%i for i in range(6)]:
            d,F=load(m); t,c,rng,fn=JOB[m[:3]] if m[:3] in JOB else JOB['op']; T,C=(mdec.Frame(mdec.demux(d,F[n])).image() for n in(t,c))
            N=fn(T,C); y=yuv(N); D=(y[0]-T[0],y[1]-T[1],y[2]-T[2]); raws={n:mdec.demux(d,F[n]) for n in rng if n in F}
            todo=[r for r in dict.fromkeys(raws.values()) if (m[:3],r) not in seen]
            for r,v in zip(todo,ex.map(remake,[(r,D,T,C) for r in todo],chunksize=4)): seen[(m[:3],r)]=v
            sec={}; k=0
            for n,r in raws.items():
                v=seen[(m[:3],r)]
                if v[0] is None: continue
                k+=1; new=v[0]; used=(8+(mdec.Frame(new).end+10+15)//16*2+3)//4*4
                for i,si in enumerate(F[n]):
                    h=bytearray(d[si*2352+24:si*2352+56]); struct.pack_into('<I',h,12,used); struct.pack_into('<4H',h,20,*struct.unpack_from('<4H',new)); b=bytes(h)+new[i*2016:i*2016+2016]
                    if b!=d[si*2352+24:si*2352+2072]: sec[si]=b
            print('%s: %d frames, %d sectors changed, %s'%(m,k,len(sec),'strength %.2f-%.2f, coarser quantiser on %d (max %.2f)'%(min(v[1] for v in seen.values()),max(v[1] for v in seen.values()),sum(v[3]>0 for v in seen.values()),max(v[3] for v in seen.values()))))
            out[m]=sec
    pickle.dump(dict(key=key,out=out),open(CACHE,'wb')); return out
if __name__=='__main__':
    o=build(); view=[]
    for m,ns in (('op',(270,274,290,304,310)),('end0',(700,722,730,800,846))):
        d,F=load(m); row=[]
        for n in ns: row.append(rgb(mdec.Frame(b''.join(o[m].get(i,d[i*2352+24:i*2352+2072])[32:] for i in F[n])).image()))
        view.append(np.hstack(row))
    Image.fromarray(np.vstack(view).astype(np.uint8)).save(os.path.join(R,'work/ui/movies_preview.png'))
