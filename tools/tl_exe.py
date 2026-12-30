"""Compile menu / item / name strings.   python tools/tl_exe.py [--todo]

work/translation/en/src/e*.txt : "022E4 English text"   ('|' = forced break, '{16x2}' prefix = window size in cells,
'=' prefix = full-width text for the memory card titles) -> work/translation/en/exe.json"""
import sys,os,glob,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build as B, vwf
ex={e['id'][1:]:e for e in B.J(B.T+'exe.json') if e['refs']}; out={}; bad=0
def rule(e):
    n=len(e['jp'].replace('\n','')); o=e['off']
    if 0x22e4<=o<0x9bb4: return dict(c=16,r=3) if n>16 or e['room']>20 else dict(c=n,r=1,pad=n)
    if o<0x2300 and n>8 and e['room']>20: return dict(c=8,r=2)
    return dict(c=n,r=1,pad=n) if e['jp'].endswith('\u3000') else None
for f in sorted(glob.glob(os.path.join(B.EN,'src/e*.txt'))):
    for l in open(f,encoding='utf-8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        k,t=l.split(' ',1); t=t.replace('|','\n')
        if k not in ex: print('unknown',k); bad+=1; continue
        e=ex[k]
        if t[0]=='=':
            t=''.join(chr(ord(c)+0xfee0) if '!'<=c<='~' else '\u3000' if c==' ' else c for c in t[1:]); n=len(e['jp'])
            if len(t)>n: print(k,'full-width text too long',len(t),n); bad+=1
            out['E'+k]=dict(raw=t.ljust(n,'\u3000')); continue
        r=rule(e); m=re.match(r'\{(\d+)x(\d+)(p?)\}',t)
        if m: r=dict(c=int(m[1]),r=int(m[2])); t=t[m.end():]; r.update(dict(pad=r['c']) if m[3] else {})
        v=dict(t=t,**r) if r else t
        B.ERR.clear(); B.layout(e,v)
        for x in B.ERR: print(x[:170].replace('\n','/')); bad+=1
        out['E'+k]=v
json.dump(out,open(B.EN+'exe.json','w',encoding='utf-8'),ensure_ascii=False,indent=0,sort_keys=True)
todo=[k for k in ex if 'E'+k not in out and ex[k]['jp'].strip('\u3000\n')]
print('%d/%d strings, %d problems; next %s'%(len(out),len(ex),bad,todo[0] if todo else '-'))
if '--todo' in sys.argv: print('\n'.join('%s %d %s'%(k,ex[k]['room'],ex[k]['jp'].replace('\n','_')) for k in todo))
