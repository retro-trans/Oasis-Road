"""Which strings / calls does a code range use?   python tools/strrefs.py <start hex> <end hex>"""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mips as m
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
r={}
en=json.load(open(R+'/work/translation/en/exe.json',encoding='utf-8'))
for x in json.load(open(R+'/work/source/text/exe.json',encoding='utf-8')):
    for y in x['refs']:
        t=en.get(x['id'],''); r[y[-1]]=(x['id'],x['jp'],(t.get('t') or t.get('raw')) if isinstance(t,dict) else t)
a,b=(int(v,16) for v in sys.argv[1:3])
for i in range((a-m.BASE)//4,(b-m.BASE)//4):
    w=m.W[i]; p=m.BASE+4*i
    if p in r: print(hex(p),*[repr(v) for v in r[p]])
    elif w>>26==3: print(hex(p),'   jal',hex(0x80000000|(w&0x3ffffff)<<2))
    elif w==0x03e00008: print(hex(p),'---- jr ra')
