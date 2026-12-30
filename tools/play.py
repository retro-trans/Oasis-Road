"""Drive the headless DuckStation in one process (py -3.11).

play.py [--out sheet.png] TOKEN...
 boot:<cue>  stop  save:N  load:N  shot  fast  slow  <button>[+button][:ms]  wait:ms  N*<token>
Frames taken by `shot` are tiled into the output sheet (320x240 each, 4 per row) and kept in work/ui/shots."""
import sys,time,os,shutil
sys.path.insert(0,os.environ.get('DUCK_AI',r'E:\Emu\DuckStationAI'))
import duck,bridge,debugger
from bridge import *
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def main():
    a=sys.argv[1:]; out=os.path.join(R,'work/ui/last.png')
    if a[0]=='--out': out=a[1]; a=a[2:]
    lock(); desktop(); shots=[]; fast=False; h=None; running=False
    pid=int(duck.PIDFILE.read_text()) if duck.PIDFILE.exists() else 0
    def win(): return wait_for(lambda: duck.game_window(pid),8)
    def run():
        nonlocal running
        if not running:
            if fast: key(h,116,True)
            tap(h,32); running=True
    def pause():
        nonlocal running
        if running:
            if fast: key(h,116,False)
            duck.freeze(h); running=False
    def snap():
        p=shot(h); q=os.path.join(R,'work/ui/shots','%s_%02d.png'%(time.strftime('%m%d_%H%M%S'),len(shots)))
        os.makedirs(os.path.dirname(q),exist_ok=True); shutil.copyfile(p,q); shots.append(q)
    toks=[]
    for t in a:
        if '*' in t: n,x=t.split('*',1); toks+=x.split(',')*int(n)
        else: toks.append(t)
    try:
        for t in toks:
            c,_,v=t.partition(':')
            if c=='stop':
                if pid and alive(pid):
                    h=wait_for(lambda: next((w for w,cl,_,vis in windows(pid) if vis and cl.startswith('Qt') and 'QWindow' in cl),None),10)
                    u.PostMessageW(h,16,0,0); wait_for(lambda: not alive(pid),30)
                duck.PIDFILE.unlink(missing_ok=True); debugger.configure(False); running=False
            elif c=='boot':
                src=v[:-3]+'bin'; e=os.path.join(R,'work/emulator'); os.makedirs(e,exist_ok=True)   # run a copy: the emulator locks its image
                q=os.path.join(e,'play.bin'); a,b=os.stat(src),os.stat(q) if os.path.exists(q) else None
                if not b or (a.st_size,int(a.st_mtime))!=(b.st_size,int(b.st_mtime)): shutil.copy2(src,q)      # skipped when unchanged
                open(os.path.join(e,'play.cue'),'w').write('FILE "play.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
                debugger.configure(True); pid=launch(__import__('pathlib').Path(e,'play.cue').resolve(strict=True)); duck.PIDFILE.write_text(str(pid))
                h=wait_for(lambda: duck.game_window(pid) if duck.LOG.exists() and 'System booted in' in duck.LOG.read_text(errors='replace') else None,90); running=True
            else:
                if h is None: h=win()
                if c=='shot': pause(); snap()
                elif c in('save','load'): pause(); duck.change_state(h,c,int(v))
                elif c in('fast','slow'): pause(); fast=c=='fast'
                else: run(); duck.play(h,[duck.parse_action(t)])
    finally:
        if h and pid and alive(pid): pause()
    if shots:
        import subprocess; subprocess.run([sys.executable,os.path.join(R,'tools/sheet.py'),out]+shots,check=True); print('%d frames -> %s'%(len(shots),out))
if __name__=='__main__': main()
