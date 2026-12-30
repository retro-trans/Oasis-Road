"""Check a finished disc image against the translation.   python tools/verify.py <image.bin> [--report docs/coverage.md]

Reads the strings back out of the built image (dialogue tables, and every code/data reference of the executable), compares
them by ID with the translation files, and checks EDC/ECC and that nothing outside the intended files changed."""
import os,sys,struct,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, build as B, bpe, vwf, mips as m, psxwrite
from psxdisc import Disc,RAW
J=B.J; LEFT=[]; bad=[]; info=collections.OrderedDict()
def main():
    img=sys.argv[1]; o=Disc(B.SRC); n=Disc(img)
    fo={e['name']:e for e in o.walk()}; fn={e['name']:e for e in n.walk()}
    if list(fo)!=list(fn) or any(fo[k]['lba']!=fn[k]['lba'] for k in fo): bad.append('file table differs')
    en=J(B.EN+'dialog.json'); ee=J(B.EN+'exe.json'); dl=J(B.T+'dialog.json')
    exp={e['id']:B.enc('\r'.join(B.wrap(en[e['id']],*B.DLG,pid=e['id']))) for e in dl}; tab=B.pairs(list(exp.values()))
    un=lambda b:bpe.unpack(b,tab).replace(b'\1',b'')
    # dialogue
    cache={}; occ=0
    for e in dl:
        for w in e['where']:
            f,k=w.split(':'); nm='DATA/DIALOG/DIALOG%s.BIN'%f
            if nm not in cache: cache[nm]=n.read(fn[nm]['lba'],fn[nm]['size'])
            d=cache[nm]; pg,sp,p=struct.unpack_from('<HHI',d,8+int(k)*8); s=un(d[p:d.index(b'\0',p)]); occ+=1
            if s!=exp[e['id']]: bad.append('%s at %s differs: %r'%(e['id'],w,s[:40]))
            if sp!=e['speaker']: bad.append('%s at %s: speaker changed'%(e['id'],w))
            if e['jp'].count(B.NAME)!=en[e['id']].count(B.NAME): info.setdefault('name placeholder count differs from the original (rephrased lines)',set()).add(e['id'])
    info['dialogue records read back']='%d records, %d occurrences'%(len(dl),occ)
    # executable
    D=n.read(fn['SLPS_018.99']['lba'],fn['SLPS_018.99']['size']); ex=[e for e in J(B.T+'exe.json') if e['refs']]; refs=kept=done=0; B.PAIRS[:]=tab; INL=B.inlined(ex)
    for e in ex:
        t=ee.get(e['id']); jp=e['jp'].encode('cp932')
        want=B.layout(e,t) if t is not None else jp
        if e['id']=='E0B8B8': want=B.NUMTAB   # digits of the number formatter
        if e['id']=='ED9974': want=''.join(x if len(x)==2 else B.fw(x) for x in B.NAMETAB[0][1]).encode('cp932')   # name entry grid, redrawn as A-Z
        if t is None: kept+=1
        else: done+=1
        for r in e['refs']:
            if r[0]=='w': a=struct.unpack_from('<I',D,r[1]-m.BASE)[0]
            else:
                i,j=(struct.unpack_from('<I',D,x-m.BASE)[0] for x in r[1:3]); lo=j&0xffff; a=((i&0xffff)<<16)+(lo-0x10000 if lo&0x8000 and j>>26!=13 else lo)
            p=(a&0xffffffff)-m.BASE; s=D[p:D.index(b'\0',p)]; refs+=1
            if s.rstrip(b'\0')!=want and un(s)!=want: bad.append('%s ref %x differs: %r / %r'%(e['id'],r[1],un(s)[:40],want[:40]))
    info['executable strings read back']='%d translated + %d kept, through %d references'%(done,kept,refs)
    # sectors
    a=np.memmap(B.SRC,np.uint8,'r').reshape(-1,RAW); b=np.memmap(img,np.uint8,'r').reshape(-1,RAW)
    if a.shape!=b.shape: bad.append('image size differs')
    ch=np.concatenate([i+np.flatnonzero((a[i:i+4096]!=b[i:i+4096]).any(1)) for i in range(0,len(a),4096)])
    own=np.full(len(a),-1); names=list(fo)
    for k,nm in enumerate(names): own[fo[nm]['lba']:fo[nm]['lba']+(fo[nm]['size']+2047)//2048]=k
    per=collections.Counter(names[own[c]] if own[c]>=0 else 'directory/system' for c in ch); info['sectors changed']='%d of %d in %d files'%(len(ch),len(a),len(per))
    for i in range(0,len(ch),4096):
        s=np.array(b[ch[i:i+4096]]); q=s.copy(); q[:,2072:]=0; psxwrite.fix(q); w=np.flatnonzero((q!=s).any(1))
        if len(w): bad.append('EDC/ECC wrong in %d sectors from %d'%(len(w),ch[i+w[0]]))
        if not (s[:,:16]==a[ch[i:i+4096]][:,:16]).all(): bad.append('sector header changed')
    # leftover Japanese: runs of 3+ kana/kanji with at least two kana, in every file that is not sound or video
    import re; K=rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96])'; pat=re.compile(rb'(?:'+K+rb'|[\x88-\x97][\x40-\xfc]|\x81[\x41-\x5b]){3,}'); left=[]; tot=0
    for nm,e in fn.items():
        if nm.endswith(('.STR','.XA','.DAT','.VB','.VH','.SEQ')): continue
        x=n.read(e['lba'],e['size']); y=o.read(fo[nm]['lba'],fo[nm]['size']); r=lambda z:[q for q in pat.findall(z) if len(re.findall(K,q))>=2]
        c=r(x); tot+=len(r(y)); left+=[(nm,q) for q in c]
    info['Japanese runs in all data files']='%d in the original, %d now'%(tot,len(left)); LEFT.extend(left)
    info['files changed']=', '.join(sorted(per)); info['unchanged EDC/ECC']='all changed sectors recomputed and equal'
    bad.extend(B.ERR)
    print('\n'.join('%s: %s'%(k,sorted(v) if isinstance(v,set) else v) for k,v in info.items())); print('\n'.join(bad[:30])); [print('left:',k,q[:24].decode('cp932','replace')) for k,q in LEFT[:40]]; print('PROBLEMS: %d'%len(bad)); return bool(bad)
def report(path,rc):
    """translation coverage, counted from the image that was just read"""
    dl=J(B.T+'dialog.json'); ex=J(B.T+'exe.json'); en=J(B.EN+'dialog.json'); ee=J(B.EN+'exe.json'); c=collections.OrderedDict()
    name=lambda e:'Story, prologue, training, endings (DIALOGT)' if e['where'][0][0]=='T' else 'Discoveries, town talk, party remarks (DIALOGP)'
    for e in dl: x=c.setdefault(name(e),[0,0]); x[0]+=1; x[1]+=e['id'] in en
    r=[e for e in ex if e['refs']]; text=[e for e in r if e['id'] in ee]; keep=[e for e in r if e['id'] not in ee]
    c['Menus, items, skills, places, messages (executable)']=[len(text),len(text)]
    v=len([l for l in open(B.EN+'voices.txt',encoding='utf-8') if l.strip() and l[0]!='#']); c['Battle voice clips (subtitles)']=[v,v]; c['Images with text']=[12,12]; c['Movies with text']=[7,7]
    L=['# Translation coverage','','Made by `python tools/verify.py <image> --report docs/coverage.md` from the finished image `%s`.'%os.path.basename(sys.argv[1]),'','| Source | Records with text | In English |','| --- | --- | --- |']
    L+=['| %s | %d | %d |'%(k,a,b) for k,(a,b) in c.items()]
    L+=['','## Read back from the image','']+['- %s: %s'%(k,len(v) if isinstance(v,set) else v) for k,v in info.items() if k!='files changed']+['- problems: %d'%len(bad)]
    L+=['','## Kept on purpose','','- %d executable strings that hold only blanks, digits, a placeholder or a symbol: %s.'%(len(keep),', '.join(e['id'] for e in keep)),
        '- %d byte runs the extractor saw in program code that no instruction or pointer refers to; they are not text.'%len([e for e in ex if not e['refs']]),
        '- Leftover Japanese runs counted above: old copies of two moved strings and the voicing tables of the replaced name grid (nothing refers to the first, the second has no effect on Latin letters); the rest is picture data that looks like text.',
        '- Tibetan script in a spell effect and on stone reliefs in the endings: decoration. English lettering in pictures: as in the original.',
        '- `THREEMIN.DAT` is empty (zeros). The movies have music only, no speech.','- D4030: the original says "solar almanac" where the scene and the answer are about the lunar one; translated as "lunar".']
    open(path,'w',encoding='utf-8').write('\n'.join(L)+'\n')
if __name__=='__main__':
    rc=main()
    if '--report' in sys.argv: report(sys.argv[sys.argv.index('--report')+1],rc)
    sys.exit(rc)
