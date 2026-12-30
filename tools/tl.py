"""Compile translation batches.   python tools/tl.py [--todo]

work/translation/en/src/b*.txt : dialogue, one row per line:  "0123 English text"   ('|' = forced line break)
-> work/translation/en/dialog.json.  Every row is measured with the real font (3 lines of 192 px).
Later files override earlier ones, so review fixes go in  z_review*.txt ."""
import sys,os,glob,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build as B, vwf
src=os.path.join(B.EN,'src'); out={}; bad=0; over={}
ids={e['id'] for e in B.J(B.T+'dialog.json')}
for f in sorted(glob.glob(src+'/*.txt')):
    if os.path.basename(f).startswith('e'): continue
    seen=set()
    for n,l in enumerate(open(f,encoding='utf-8'),1):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        k,t=l.split(' ',1); k='D'+k; t=t.strip().replace('|','\n')
        if k not in ids: print(f,n,'unknown id',k); bad+=1; continue
        if k in seen: print(f,n,'duplicate',k); bad+=1
        seen.add(k)
        miss={c for c in t if c not in '\n\u25cb' and c not in vwf.G}
        if miss: print(k,'no glyph',ascii(miss)); bad+=1; continue
        B.ERR.clear(); L=B.wrap(t,*B.DLG,pid=k)
        if B.ERR:
            over[k]=('%s over by %dpx: %s'%(k[1:],sum(vwf.width(x.replace(B.NAME,'N'*8)) for x in L[3:]) or 1,' '.join(L)))
        else: over.pop(k,None)
        out[k]=t
json.dump(out,open(B.EN+'dialog.json','w',encoding='utf-8'),ensure_ascii=False,indent=0,sort_keys=True)
for v in over.values(): print(v)
bad+=len(over); todo=sorted(ids-set(out))
print('%d/%d rows translated, %d problems; next %s'%(len(out),len(ids),bad,todo[0] if todo else '-'))
if '--todo' in sys.argv: print(' '.join(todo))
