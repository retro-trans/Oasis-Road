"""Show any dialogue line of the current build in the running game.   py -3.11 tools/scene.py D3507-D3515 D4482 ...

Needs a --debug session and state 7 (last line of Ribhus' speech in the opening, made with THIS build; docs/debug_tools.md).
The opening's table (DIALOGTC, 36 records) sits at TABLE with absolute pointers. A page is copied to the window buffer when
it opens, so the records of the NEXT page (20-35) are pointed at the requested texts with their own speakers; then the
scene is stepped with Circle and one frame is taken per line.
Only emulator memory changes. Output: work/ui/scene/<ids>.png + the frames in work/ui/shots."""
import json,os,struct,subprocess,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
TABLE=0x8019392c; TEXT=TABLE+8+37*8; ROOM=2174-8-37*8; FREE=range(20,36)     # records of the second page
D=os.path.join(os.environ.get('DUCK_AI','E:/Emu/DuckStationAI'),'duck.py'); H=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(H,'..')
J=lambda p:json.load(open(os.path.join(R,p),encoding='utf-8'))
def run(*a): return subprocess.run([sys.executable,*a],capture_output=True,text=True)
def write(a,b):
    for i in range(0,len(b),1024):
        r=run(D,'debug','write','%x'%(a+i),b[i:i+1024].hex())
        if r.returncode: sys.exit(r.stdout+r.stderr)
def packed(ids):
    """the exact bytes of the built image, so what is shown is what is on the disc"""
    import glob; from psxdisc import Disc
    img=sorted(glob.glob(os.path.join(R,'work/output/*.bin')))[-1]; d=Disc(img); fs={e['name']:e for e in d.walk()}; c={}; out=[]
    dl={e['id']:e for e in J('work/source/text/dialog.json')}
    for i in ids:
        f,k=dl[i]['where'][0].split(':'); n='DATA/DIALOG/DIALOG%s.BIN'%f
        if n not in c: c[n]=d.read(fs[n]['lba'],fs[n]['size'])
        pg,sp,o=struct.unpack_from('<HHI',c[n],8+8*int(k)); out.append((sp,c[n][o:c[n].index(b'\0',o)+1]))
    return out
def main():
    ids=[]
    for a in sys.argv[1:]:
        x=a.replace('D','').split('-'); ids+=['D%04d'%i for i in range(int(x[0]),int(x[-1])+1)]
    L=packed(ids); n=0; part=0
    while n<len(L):
        tab=b''; txt=b''; first=n
        while n<len(L) and n-first<len(FREE):
            sp,b=L[n]; b+=b'\0'*(len(b)&1)
            if len(txt)+len(b)>ROOM: break
            tab+=struct.pack('<HHI',502,sp,TEXT+len(txt)); txt+=b; n+=1
        run(os.path.join(H,'play.py'),'load:7'); write(TEXT,txt); write(TABLE+8+8*FREE[0],tab)
        out=os.path.join(R,'work/ui/scene'); os.makedirs(out,exist_ok=True); out=os.path.join(out,'%s_%s.png'%(ids[first],ids[n-1]))
        # typewriter text: the first Circle completes nothing here, so wait for the line, take it, go on
        r=run(os.path.join(H,'play.py'),'--out',out,'fast','%d*circle:80,wait:700,shot'%(n-first)); print((r.stdout+r.stderr).strip().splitlines()[-1])
if __name__=='__main__': main()
