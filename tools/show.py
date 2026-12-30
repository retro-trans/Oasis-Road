"""show.py <first> <last>  or  show.py find <regex> : print dialogue rows compactly ( _ = full-width space )"""
import json,os,sys,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.stdout.reconfigure(encoding='utf-8')
dl=json.load(open(R+'/work/source/text/dialog.json',encoding='utf-8'))
def row(e): return '%s %d/%d%s %s'%(e['id'][1:],e['page'],e['speaker'],'' if len(e['where'])==6 else '['+''.join(sorted({w[1] for w in e['where']}))+']',re.sub('_{2,}','_',e['jp'].replace('\u3000','_')))
if sys.argv[1]=='find':
    for e in dl:
        if re.search(sys.argv[2],e['jp'].replace('\u3000','_')): print(row(e))
else:
    pg=None
    for e in dl[int(sys.argv[1]):int(sys.argv[2])]: print(row(e))
