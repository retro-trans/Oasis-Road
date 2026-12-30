"""Map text seen on screen to its record:  python tools/find.py "gather the Seeds"      (English, or a record ID)
Prints ID, place on the disc, original, translation and how the line is wrapped. Reads local source text; console only."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build as B
q=' '.join(sys.argv[1:]).lower(); flat=lambda s:' '.join(s.split())
for n in('dialog','exe'):
    en=B.J(B.EN+n+'.json')
    for e in B.J(B.T+n+'.json'):
        v=en.get(e['id'],''); t=v if isinstance(v,str) else v.get('t',v.get('raw',''))
        if q!=e['id'].lower() and q not in flat(t).lower(): continue
        if n=='dialog': print(e['id'],'speaker',e['speaker'],'page',e['page'],', '.join('DIALOG%s record %s'%tuple(w.split(':')) for w in e['where'][:6]))
        else: print(e['id'],'SLPS_018.99 +0x%x'%e['off'],'used at',', '.join('%x'%r[1] for r in e['refs'][:6]))
        print('  ',flat(e['jp'].replace('\u3000',' '))); print('  ',' / '.join(B.wrap(t,*B.DLG)) if n=='dialog' else t.replace('\n',' / '))
