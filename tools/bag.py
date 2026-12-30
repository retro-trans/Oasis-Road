"""Put items into the bag of the running game (map or town):  py -3.11 tools/bag.py "Name" ["Name" ...]
The bag is a zero-ended list of pointers at 801edeac (blue area: 8 slots without a container)."""
import sys,os,struct,json
sys.path.insert(0,os.environ.get('DUCK_AI',r'E:\Emu\DuckStationAI'))
import duck,debugger
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); J=lambda p:json.load(open(os.path.join(R,p),encoding='utf-8'))
s={e['id']:e for e in J('work/source/text/exe.json')}; name={}
for k,v in J('work/translation/en/exe.json').items():
    v=(v.get('t') if isinstance(v,dict) else v) or ''
    for r in s[k]['refs']:
        if r[0]=='w' and 0x800e9a34<=r[1]<0x800ec000 and (r[1]-0x800e9a34)%28==4: name.setdefault(v.strip(),r[1]-4)
if __name__=='__main__':
    if sys.argv[1:]==['-l']: print(', '.join(name)); sys.exit()
    with debugger.Debugger(int(duck.PIDFILE.read_text())) as d:
        t=struct.unpack('<500I',d.read(0x80114a00,2000)); at={v:0x80114a00+4*i for i,v in enumerate(t)}
        d.expect_ok('M801edeac,%x:%s'%(4*len(sys.argv),b''.join(struct.pack('<I',at[name[n]]) for n in sys.argv[1:]).hex()+'00000000'))
