"""English script in record order for proofreading: python tools/readthrough.py <first> <last>   ('#n' = speaker id changes)"""
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); J=lambda p:json.load(open(os.path.join(R,p),encoding='utf-8'))
t=J('work/translation/en/dialog.json'); a,b=int(sys.argv[1]),int(sys.argv[2]); s=None; o=[]
for e in J('work/source/text/dialog.json'):
    n=int(e['id'][1:])
    if a<=n<=b and e['id'] in t:
        if e['speaker']!=s: s=e['speaker']; o.append('#%s'%s)
        o.append('%d %s'%(n,t[e['id']].replace('\u25cb'*8,'<PC>').replace('\n','|')))
print('\n'.join(o))
