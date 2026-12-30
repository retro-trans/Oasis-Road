"""Jump to a story step (see docs/debug_tools.md):  py -3.11 tools/jump.py <step> [--out sheet.png] [play.py tokens]
Loads state 7 (end of Ribhus' speech in the opening), sets the progress counter so that the next step is <step>, finishes the scene."""
import os,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(os.environ.get('DUCK_AI','E:/Emu/DuckStationAI'),'duck.py'); STEP=0x80113760
run=lambda *a: subprocess.run([sys.executable,*a],capture_output=True,text=True)
def main():
    k=int(sys.argv[1]); a=sys.argv[2:]; o=[]
    if a[:1]==['--out']: o,a=a[:2],a[2:]
    run(os.path.join(H,'play.py'),'load:7'); r=run(D,'debug','write','%x'%STEP,(k-1).to_bytes(2,'little',signed=True).hex())
    if r.returncode: sys.exit(r.stdout+r.stderr)
    r=run(os.path.join(H,'play.py'),*o,'fast','17*circle:80,wait:450',*(a or ['wait:2500','shot'])); print((r.stdout+r.stderr).strip().splitlines()[-1])
if __name__=='__main__': main()
