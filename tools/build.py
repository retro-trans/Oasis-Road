"""Build the English disc image.   python tools/build.py <version> [--test]

Inputs : original .bin, work/source/text/*.json, work/translation/en/{dialog,exe}.json
Output : work/output/Oasis Road (English v<version>).bin/.cue
Every string is measured with the real font: a line that does not fit its window fails the build."""
import os,sys,json,struct,shutil,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vwf,bpe,mips as m
from psxdisc import Disc
from psxwrite import Writer
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
SRC=os.path.join(R,'Oasis Road (Japan).bin'); T=os.path.join(R,'work/source/text/'); EN=os.path.join(R,'work/translation/en/')
J=lambda p:json.load(open(p,encoding='utf-8'))
DLG=(16,3)                                   # dialogue window, cells
POOLS=[(0x22e4,0x9e1c),(0x9e34,0x9e90)]          # 0x9e1c-0x9e33 is a debug format string
ERR=[]
inpool=lambda o:any(x<=o<y for x,y in POOLS)
def wrap(s,cols,rows,pid=''):
    """word-wrap by real pixel width; '\\n' in the text is a forced break"""
    out=[]
    for para in s.split('\n'):
        body=para.lstrip(' '); lead=para[:len(para)-len(body)] if body else ''; cur=''
        for w in (lead+body.split(' ')[0],*body.split(' ')[1:]):
            t=cur+' '+w if cur else w
            if fits(t,cols): cur=t
            else: out.append(cur); cur=w
        out.append(cur)
    for l in out:
        if not fits(l,cols): ERR.append('%s: too wide (%d cols): %s'%(pid,cols,l))
    if len(out)>rows: ERR.append('%s: %d lines > %d: %s'%(pid,len(out),rows,' | '.join(out)))
    return out
NAME='\u25cb'*8                               # player name, replaced at run time
def fits(l,cols):
    l=l.replace(NAME,'NNNNNNNN'); return vwf.width(l)-1<=cols*vwf.CELL and len(vwf.cells(l))<=cols
def enc(s):
    """str -> bytes; Latin is single byte, anything else (kept symbols, full-width) is Shift-JIS"""
    return s.encode('cp932')
def name_align(b):
    """the engine looks for the placeholder at even offsets only; 0x01 is skipped by print"""
    i=b.find(b'\x81\x9b'); return b[:i]+b'\1'+b[i:] if i%2==1 and i>0 else b
def pad(line,cells):
    """pad with full-width spaces so the text covers as many cells as the original did"""
    return enc(line)+b'\x81\x40'*max(0,cells-len(vwf.cells(line)))
def right_align(b):
    """map headers put one full-width space in front for each of the 8 cells the name leaves free, at two bytes a cell
    (odd byte dropped, trailing blanks not counted); 0x01 bytes, which print skips, fill up names with wide letters"""
    n=len(b)
    while b[:n].endswith(b'\x81\x40'): n-=2
    t=b[:n].decode('cp932')
    if not t.isascii() or vwf.width(t)<=n//2*12+1: return b
    return b[:n]+b'\1'*((vwf.width(t)-1+11)//12*2-n)+b[n:]
def dialogs(files,en,missing):
    dl=J(T+'dialog.json'); by={}
    txt={e['id']:enc('\r'.join(wrap(en[e['id']],*DLG,pid=e['id']))) for e in dl if e['id'] in en}
    tab=pairs(list(txt.values()))
    for e in dl:
        if e['id'] in en: b=name_align(bpe.pack(txt[e['id']],tab)); assert bpe.unpack(b,tab).replace(b'\1',b'')==txt[e['id']]
        else: missing.append(e['id']); b=bytes.fromhex(e['raw'])
        for w in e['where']: by[w]=b
    for nm in [n for n in files if '/DIALOG/' in n]:
        d=files[nm]; n=struct.unpack_from('<H',d,6)[0]; k2=nm[-6:-4]
        head=bytearray(d[:8+8*n]); body=bytearray(); pos={}; end=d[8+8*n:]
        base=8+8*n
        for k in range(n):
            o=struct.unpack_from('<I',d,8+k*8+4)[0]
            if o==0xffffffff: continue
            b=by['%s:%d'%(k2,k)]
            if b not in pos:
                pos[b]=base+len(body); body+=b+b'\0'
                if len(body)&1: body+=b'\0'
            struct.pack_into('<I',head,8+k*8+4,pos[b])
        new=bytes(head+body)
        lim=(len(d)+2047)//2048*2048
        STAT.append((nm[-6:-4],len(d),len(new)))
        if len(new)>lim: ERR.append('%s grew past its buffer: %d > %d'%(nm,len(new),lim))
        files[nm]=new.ljust(len(d),b'\0')[:max(len(d),len(new))]
def pairs(texts):
    """pair table, cached by content (training takes seconds)"""
    import hashlib
    h=hashlib.sha1(b'\0'.join(texts)).hexdigest(); c=os.path.join(R,'work/bpe_cache.json')
    if os.path.exists(c):
        j=J(c)
        if j['key']==h: PAIRS[:]=[tuple(x) for x in j['tab']]; return PAIRS
    cut=[x for t in texts for x in t.split(NAME.encode('cp932'))]
    PAIRS[:]=bpe.train(cut); json.dump(dict(key=h,tab=PAIRS),open(c,'w')); return PAIRS
PAIRS=[];STAT=[]
def inlined(ex):
    """strings the code copies onto the stack with a fixed length (the original length + 1)"""
    out=set(); L=(32,33,34,35,36,37,38)
    for x in ex:
        for r in x['refs']:
            if r[0]=='w': continue
            i=(r[2]-m.BASE)//4; reg=m.W[i]>>16&31
            for w in m.W[i+1:i+40]:
                op=w>>26; dst=(w>>16&31) if op else (w>>11&31)
                if op in L and (w>>21&31)==reg: out.add(x['id']); break
                if dst==reg and (op in(9,13,15) or op in L or (op==0 and w)): break
    return out
def voices():
    out={}
    for l in open(EN+'voices.txt',encoding='utf-8'):
        if l[0]=='#' or not l.strip(): continue
        k,t=l.rstrip('\n').split(' ',1); c,h=map(int,k.split('.')); L=[enc(x) for x in wrap(t,8,99,'V'+k)]
        b=b'\n'.join([b'\r'.join(L[i:i+2]) for i in range(0,len(L),2)]); out[c*4+h]=b
        if len(L)>4: ERR.append('voice %s needs %d rows: %r'%(k,len(L),L))
    return out
def exe(D,en,missing):
    D=bytearray(D); ex=[e for e in J(T+'exe.json') if e['refs']]; wd=lambda a:struct.unpack_from('<I',D,a-m.BASE)[0]
    VT=(POOLS[0][0]+3)&~3; P,info=vwf.patches(list(zip(bpe.CODES,PAIRS)),VT+m.BASE)
    for a,b in P:
        if not inpool(a-m.BASE): D[a-m.BASE:a-m.BASE+len(b)]=b
    pool={}; todo=[]; INL=inlined(ex)
    for e in ex:
        t=en.get(e['id'])
        if t is None:
            if e['id'] not in KEEP and e['jp'].strip('\u3000\n'): missing.append(e['id'])
            b=NUMTAB if e['id']=='E0B8B8' else e['jp'].encode('cp932')
        else: b=layout(e,t)
        if e['id'] in INL and len(b)>len(e['jp'].encode('cp932')):
            b=bpe.pack(b,PAIRS)
            if len(b)>len(e['jp'].encode('cp932')): ERR.append('%s: %d bytes, the game copies only %d'%(e['id'],len(b),len(e['jp'].encode('cp932'))))
        # descriptions are only ever printed, so they can be stored compressed
        if 0x22e4<=e['off']<0x9bb4 and e['room']>20 and t is not None: b=bpe.pack(b,PAIRS)
        if inpool(e['off']): todo.append((e,b))
        elif len(b)<e['room'] : o=e['off']; D[o:o+e['room']]=b.ljust(e['room'],b'\0')
        else: todo.append((e,b))
    # nothing but known strings may live in the pools
    cov=bytearray(D)
    for e in J(T+'exe.json'):
        if inpool(e['off']):
            if not e['refs']: ERR.append('pool string without reference '+e['id'])
            n=len(e['jp'].encode('cp932')); cov[e['off']:e['off']+n]=b'\0'*n
    free=[]
    for x,y in POOLS:
        if any(cov[x:y]): ERR.append('pool holds unknown data at %s'%[hex(x+i) for i,c in enumerate(cov[x:y]) if c][:8])
        D[x:y]=b'\0'*(y-x); free.append([x,y])
    free[0][0]=VT+116+vwf.WONLEN; vt=[0]*56             # 14 x 4 subtitle pointers, then the pending one
    for k,b in voices().items(): todo.append((dict(id='V%d'%k,refs=[],voice=k),bpe.pack(b,PAIRS)))
    for e,b in sorted(todo,key=lambda x:-len(x[1])):
        if b not in pool:
            f=next((f for f in free if f[1]-f[0]>len(b)),None)
            if f is None: raise SystemExit('string pool overflow at %s'%e['id'])
            pool[b]=f[0]; D[f[0]:f[0]+len(b)]=b; f[0]+=len(b)+1
        a=pool[b]+m.BASE
        if 'voice' in e: assert a>>16==0x8001; vt[e['voice']]=a&0xffff
        for r in e['refs']:
            if r[0]=='w': struct.pack_into('<I',D,r[1]-m.BASE,a)
            else:
                lo=a&0xffff; hi=(a+0x8000)>>16
                i,j=r[1]-m.BASE,r[2]-m.BASE
                w=struct.unpack_from('<I',D,i)[0]; struct.pack_into('<I',D,i,w&0xffff0000|hi)
                w=struct.unpack_from('<I',D,j)[0]; struct.pack_into('<I',D,j,w&0xffff0000|lo)
    struct.pack_into('<56H',D,VT,*vt)
    for a,b in P:
        if inpool(a-m.BASE): D[a-m.BASE:a-m.BASE+len(b)]=b
    for o,page in NAMETAB:                    # name entry: 6 rows of 5 + 5 cells, two bytes each
        b=b''.join(x.encode('cp932') if len(x)==2 else fw(x).encode('cp932') for x in page); assert len(b)==120,len(b); D[o:o+120]=b
    print('exe string pool: %d bytes free'%sum(y-x for x,y in free)); return bytes(D)
fw=lambda t:''.join(chr(ord(c)+0xfee0) if '!'<=c<='~' else '\u3000' if c==' ' else c for c in t)
# cells 56/57 (voicing marks in the original) do nothing for Latin, 58 switches the page, 59 ends the entry
NAMETAB=[(0xd9974,list("ABCDEFGHIJKLMNOPQRSTUVWXYZ\u2019-.!abcdefghijklmnopqrstuvwxyz  ")+['1 ','OK']),
         (0xd99ed,list("0123456789!?&+-.,:;\u2019()/*=     "+' '*28)+['A ','OK'])]
# digits 0-9 and the leading blank of the number formatter (800cd724), two bytes each: Latin digit + skipped byte
NUMTAB=b''.join(b'%d\1'%i for i in range(10))+b'\1\1'
KEEP={'E009C0','E08C3C','E08C50','E0B884','E0B8B8','ED9974','ED9A68','E104198','E104430'}
def layout(e,t):
    # 0x0a means "wait and clear" in the typewriter windows, 0x0d is a line break everywhere; the original strings
    # wrap by filling rows with full-width spaces, so only strings that really contain 0x0a keep it
    b=layout_(e,t); k=e['jp'].count('\n'); L=b.split(b'\n')      # keep as many page breaks as the original has, in front
    return b'\n'.join(L[:k]+[b'\r'.join(L[k:])]) if len(L)>k else b
def layout_(e,t):
    if isinstance(t,dict) and "raw" in t: return enc(t["raw"])
    if isinstance(t,dict):                    # {"t":text,"c":cols,"r":rows,"pad":cells}
        L=wrap(t['t'],t['c'],t.get('r',1),e['id'])
        if t.get('pad'): L=[pad(x,t['pad']) for x in L]
        else: L=[enc(x) for x in L]
        if t.get('pad') and 'E08CA'<=e['id'][:5]<'E09B' and len(e['id'])==6: L=[right_align(x) for x in L]
        return b'\n'.join(L)
    jp=e['jp']
    if '\n' not in t and '\n' not in jp:
        n=len(jp) if jp.endswith('\u3000') else 0
        lead=len(t)-len(t.lstrip('\u3000')); body=t[lead:]; need=lead+(len(vwf.cells(body)) if body.isascii() and body else len(body))
        if need>max(len(jp),1): ERR.append('%s: %r needs %d cells, original %d'%(e['id'],t,need,len(jp)))
        return pad(t,n) if t.isascii() else enc(t)
    return enc(t)
def main():
    ver=sys.argv[1]; test='--test' in sys.argv; t0=time.time(); os.makedirs(os.path.join(R,'work/output'),exist_ok=True)
    d=Disc(SRC); idx=[e for e in d.walk() if not e['name'].endswith(('.STR','.XA','.DAT'))]
    files={e['name']:d.read(e['lba'],e['size']) for e in idx}; orig=dict(files)
    rd=lambda n:J(EN+n) if os.path.exists(EN+n) else {}
    miss=[]; dialogs(files,rd('dialog.json'),miss); nd=len(miss)
    files['SLPS_018.99']=exe(files['SLPS_018.99'],rd('exe.json'),miss)
    files['DATA/COMMON/FONT.BIN']=vwf.font_patch(files['DATA/COMMON/FONT.BIN'])
    try:
        import images; images.apply(files)
    except ImportError: print('(no image patches yet)')
    if ERR:
        open(os.path.join(R,'work/build_errors.txt'),'w',encoding='utf-8').write('\n'.join(ERR))
        print(len(ERR),'errors -> work/build_errors.txt'); print('\n'.join(x[:150] for x in ERR[:25]).encode('ascii','replace').decode())
        if not test: sys.exit(1)
    if nd or len(miss)>nd: print('untranslated: %d dialogue, %d executable'%(nd,len(miss)-nd))
    out=os.path.join(R,'work/output','Oasis Road (English v%s).bin'%ver); shutil.copyfile(SRC,out); w=Writer(out); n=0
    for e in idx:
        b=files[e['name']]
        if b==orig[e['name']]: continue
        n+=1; old=(e['size']+2047)//2048; new=(len(b)+2047)//2048
        assert new<=old,(e['name'],old,new)
        w.write(e['lba'],b)
        if len(b)!=e['size']:
            l,p=e['diroff']; l+=p//2048; p%=2048
            w.patch(l,p+10,struct.pack('<I',len(b))+struct.pack('>I',len(b)))
    import movie_text; lb={e['name']:e['lba'] for e in d.walk()}
    for k,v in movie_text.build().items(): w.replace(lb['MOVIE/%s.STR'%k.upper()],v)
    w.f.close()
    open(out[:-3]+'cue','w').write('FILE "%s" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'%os.path.basename(out))
    print('%d files changed, 7 movies, %.1fs -> %s'%(n,time.time()-t0,out))
if __name__=='__main__': main()
