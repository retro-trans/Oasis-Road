"""Extract all text into work/source/text/*.json (Japanese: never commit).

dialog.json : unique dialogue strings {id, jp, where:[file:index,...], page, speaker}
exe.json    : strings in SLPS_018.99 {id(file offset), jp, room, refs}
"""
import os,sys,json,struct,glob,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mips as m
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
SRC=os.path.join(R,'work/source/files/'); OUT=os.path.join(R,'work/source/text/')
EXE_RANGES=[(0x800,0x9f00),(0xb600,0xb900),(0xd9900,0xd9c00),(0x103f00,0x104600)]
def dialog():
    seen={}; order=[]
    for f in sorted(glob.glob(SRC+'DATA/DIALOG/*.BIN'),key=lambda p:('T' in p[-6:-4],p)):
        d=open(f,'rb').read(); n=struct.unpack_from('<H',d,6)[0]; nm=os.path.basename(f)[6:8]
        for k in range(n):
            pg,sp,o=struct.unpack_from('<HHI',d,8+k*8)
            if o==0xffffffff: continue
            s=d[o:d.index(b'\0',o)]
            key=(s,sp)
            if key not in seen: seen[key]={'jp':s.decode('cp932'),'raw':s.hex(),'speaker':sp,'page':pg,'where':[]}; order.append(seen[key])
            seen[key]['where'].append('%s:%d'%(nm,k))
    for i,e in enumerate(order): e['id']='D%04d'%i
    return order
def exe():
    D=m.D; out=[]
    # every address materialised in code or stored as a word
    want={}
    for i,w in enumerate(m.W):
        if m.BASE+0x800<=w<m.BASE+0xa000 or m.BASE+0xb600<=w<m.BASE+0xb900 or m.BASE+0x103f00<=w<m.BASE+0x104600: want.setdefault(w,[]).append(['w',m.BASE+4*i])
        if w>>26==15:
            r=(w>>16)&31; hi=(w&0xffff)<<16
            for k in range(1,16):
                if i+k>=len(m.W): break
                x=m.W[i+k]
                if x>>26==9 and (x>>21)&31==r:
                    im=x&0xffff; im-=0x10000 if im&0x8000 else 0
                    want.setdefault((hi+im)&0xffffffff,[]).append(['c',m.BASE+4*i,m.BASE+4*(i+k)])
                if (x>>26 in(9,13,15,35) and (x>>16)&31==r): break
    pat=re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n])+')
    for a,b in EXE_RANGES:
        for mm in pat.finditer(D,a,b):
            s=mm.group(); o=mm.start()
            try: t=s.decode('cp932')
            except UnicodeDecodeError: continue
            if not any(ord(c)>0x7f for c in t): continue
            e=mm.end(); z=e
            while D[z]==0 and z<e+8: z+=1
            out.append({'id':'E%05X'%o,'off':o,'jp':t,'room':((e+4)&~3)-o,'zeros':z-e,'refs':want.get(o+m.BASE,[])})
    return out
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    dl=dialog(); ex=exe()
    json.dump(dl,open(OUT+'dialog.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    json.dump(ex,open(OUT+'exe.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print('dialog',len(dl),'exe',len(ex),'exe w/o refs',[(e['id'],e['jp'][:12]) for e in ex if not e['refs']][:60])
    import collections; print(collections.Counter(len(e['refs']) for e in ex))
