"""Rendering simulation of the variable-width font, and its comparison with the real game.

 python tools/preview.py D3507 D4648 ...                 native-size (320x240) simulation -> work/ui/preview/<id>.png
 python tools/preview.py --pair <frame.png> D3507 ...    also compare with real frames, in the same order (tools/scene.py
                                                         writes them); output pairs "simulated | in game" -> work/ui/preview/pairs.png
The simulation reads the converted glyphs and widths (tools/font/latin.txt through vwf.py) and the wrapping of build.py."""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import build as B, vwf
X0,Y0,DY=94,184,15                       # first glyph column and row, line pitch of the dialogue window (measured in game)
GRAD=[(233,219,180),(231,214,173),(226,210,160),(222,206,148),(219,200,142),(214,189,132),(212,185,126),(173,145,90),(173,145,90),(173,145,90),(173,145,90)]
OUT=os.path.join(B.R,'work/ui/preview')
def rows(id,en): return B.wrap(en[id],*B.DLG,pid=id)
def ink(lines):
    m=np.zeros((240,340),bool)
    for n,l in enumerate(lines):
        x=X0
        for c in l:
            if c=='\u25cb': x+=12; continue
            adv,top,rr=vwf.G[c]
            for k,r in enumerate(rr):
                y=Y0+n*DY+max(top,1)+k-1
                for i,p in enumerate(r):
                    if p=='#': m[y,x+i]=1
            x+=adv
    return m[:,:320]
def around(m):
    o=np.zeros_like(m)
    for dy,dx in((-1,0),(1,0),(0,-1),(0,1)): o|=np.roll(np.roll(m,dy,0),dx,1)      # the corners are only half dark in the game
    return o&~m
def draw(m,lines):
    a=np.zeros((240,320,3),np.uint8); a[186:227,91:293]=(49,107,82); a[around(m)]=(8,8,8)
    for n in range(len(lines)):
        for k in range(11):
            y=Y0+n*DY+k
            if y<240: a[y][m[y]]=GRAD[k]
    return a
def main():
    a=sys.argv[1:]; fr=[]
    if a and a[0]=='--pair': a=a[1:]; fr=[x for x in a if x.endswith('.png')]; a=[x for x in a if not x.endswith('.png')]
    en=B.J(B.EN+'dialog.json'); os.makedirs(OUT,exist_ok=True); strips=[]
    for i,id in enumerate(a):
        L=rows(id,en); m=ink(L); p=draw(m,L); Image.fromarray(p).save(os.path.join(OUT,id+'.png')); w=max(B.vwf.width(x.replace(B.NAME,'N'*8))-1 for x in L)
        t='%s %d lines, widest %d of 192 px'%(id,len(L),w)
        if fr:
            g=np.array(Image.open(fr[i]).convert('RGB')).astype(int); hit=g.max(2)>=45      # text pixels
            gold=(g[...,0]>=140)&(g[...,0]-g[...,2]>=45); circ=np.zeros_like(hit)                 # text colour, for pixels that should not be there
            for n,l in enumerate(L):
                if '\u25cb' in l: x=X0+vwf.width(l[:l.index('\u25cb')]); circ[Y0+n*DY-1:Y0+n*DY+13,x-1:x+98]=1
            q=m&~circ; t+=': %d of %d text pixels lit in the game, %d wrong neighbours'%((hit&q).sum(),q.sum(),(gold&around(m)&~circ).sum())
            strips.append(np.concatenate([p[178:232],g[178:232].astype(np.uint8)],1))
        print(t)
    if strips: Image.fromarray(np.concatenate(strips)).save(os.path.join(OUT,'pairs.png')); print('->',os.path.join(OUT,'pairs.png'))
if __name__=='__main__': main()
