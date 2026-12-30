"""Memory helper for the private debug session (py -3.11).
 mem.py dump <file>             save the 2 MB of RAM
 mem.py down <a> <b> [<c>]      16-bit values that drop from dump to dump (small, non-negative)
 mem.py w16 <addr>=<val> ...    write 16-bit values
 mem.py r16 <addr> <count>      read 16-bit values
 mem.py win                     in battle: enemies to 1 HP, the party to full HP and power (table 80129940, 0x30 bytes each)
 mem.py food <n>                food, fuel (both <n>) and 999 gold, on the map or in town"""
import sys,os,struct
sys.path.insert(0,os.environ.get('DUCK_AI',r'E:\Emu\DuckStationAI'))
import duck,debugger
def main():
    o,*a=sys.argv[1:]
    if o=='down':
        f=[struct.unpack('<1048576H',open(x,'rb').read()) for x in a]
        for i,v in enumerate(zip(*f)):
            if 0<v[0]<1000 and all(x>=y for x,y in zip(v,v[1:])) and v[0]>v[-1]: print('%08x'%(0x80000000+i*2),v)
        return
    with debugger.Debugger(int(duck.PIDFILE.read_text())) as d:
        if o=='dump': open(a[0],'wb').write(d.read(0x80000000,0x200000))
        elif o=='r16': n=int(a[1]); print(struct.unpack('<%dH'%n,d.read(int(a[0],16),n*2)))
        elif o=='win':
            t=d.read(0x80129940,0x30*13)
            for k in range(12):
                f,h=struct.unpack_from('<2H',t,k*48+0x30)
                if h&255: d.expect_ok('M%x,2:%s'%(0x80129972+k*48,'0103' if f else '6305')); print(k,'enemy' if f else 'party',h&255,h>>8)
        elif o=='food':
            w=lambda p,v: d.expect_ok('M%x,2:%s'%(p,struct.pack('<H',v).hex()))
            for p,v in((0x801edff0,int(a[0])),(0x801edff4,int(a[0])),(0x801edffc,999)): w(p,v)
        elif o=='w16':
            for x in a: p,v=x.split('='); d.expect_ok('M%x,2:%s'%(int(p,16),struct.pack('<H',int(v)).hex()))
main()
