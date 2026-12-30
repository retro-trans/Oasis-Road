"""List the places of the current region in the running game (py -3.11 tools/region.py [--find id...|--find all]).
A region is established when every required town has been found (test at 800a8228). --find marks them as found (cheat)."""
import sys,os,struct
sys.path.insert(0,os.environ.get('DUCK_AI',r'E:\Emu\DuckStationAI'))
import duck,debugger
with debugger.Debugger(int(duck.PIDFILE.read_text())) as d:
    w=lambda a: struct.unpack('<I',d.read(a,4))[0]
    g=w(0x80113758+0xa8); s=g+0x84; r=w(w(s+0x18)); need=[]
    for b in struct.unpack('12b',d.read(r+8,12)):
        if b<0: break
        need.append(b)
    want=sys.argv[2:] if sys.argv[1:2]==['--find'] else []
    print('object %08x'%g,'required',need)
    for i in range(62):
        p=s+0x1c+12*i; q,x,f=struct.unpack('<3I',d.read(p,12))
        if not 0x80010000<=q<0x80200000: continue
        t,k=struct.unpack('2b',d.read(q,2)); raw=d.read(q,16).hex()
        if t==0:
            if k in need and not f&255 and (want==['all'] or str(k) in want): d.expect_ok('M%x,1:01'%(p+8)); f|=1
            print(i,'town',k,'required' if k in need else '','found' if f&255 else 'not found','%08x %08x'%(x,f),raw)
        elif '-v' in sys.argv: print(i,t,k,'%08x %08x'%(x,f),raw)
