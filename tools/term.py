"""How was a term translated?   python tools/term.py [-n N] <japanese> [<japanese> ...]   (reads local source text)"""
import json,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); J=lambda p:json.load(open(os.path.join(R,p),encoding='utf-8'))
a=sys.argv[1:]; n=2
if a[:1]==['-n']: n=int(a[1]); a=a[2:]
d={e['id']:e['jp'].replace('\n','') for e in J('work/source/text/dialog.json')}; t=J('work/translation/en/dialog.json')
for k in a:
    m=[i for i in d if k in d[i]]
    print(k,len(m),*['%s %s'%(i,t.get(i,'?')[:95].replace('\n','|')) for i in m[:n]],sep=' / ')
