"""Emulator check of the victory subtitles in the running session (started with --debug).
usage: py -3.11 tools/voicetest.py <character id> <channel 1-4> [play tokens after the voice has started]
State 5 = training fight, target cursor on an enemy that falls in this round. The training team has no leader, so the player record gets the voice
and slot 0 is made the leader at the portrait check; only emulator memory is changed."""
import json,os,subprocess,sys
D=os.path.join(os.environ.get('DUCK_AI','E:/Emu/DuckStationAI'),'duck.py'); H=os.path.dirname(os.path.abspath(__file__))
def dbg(*a):
    r=subprocess.run([sys.executable,D,'debug',*a],capture_output=True,text=True); return json.loads(r.stdout or '{}')
def play(*a): return subprocess.run([sys.executable,os.path.join(H,'play.py'),*a],capture_output=True,text=True).stdout.strip()
c,v=int(sys.argv[1]),int(sys.argv[2]); REC=0x800f33b8+0x24*21
play('load:5')
for a,b in ((0,'%02x'%c),(8,'%02x'%c),(24,'%02x'%v*4)): dbg('write','%x'%(REC+a),b)
for _ in range(4):                                   # rounds vary: confirm until the scene starts
    play('slow','circle:80'); r=dbg('until','80059be0','--timeout','9')
    if 'registers' in r: break
if 'registers' not in r: sys.exit('victory scene not reached: %r'%r)
dbg('write','%x'%(int(r['registers']['a1'],16)+0x33),'00')
print(play(*(sys.argv[3:] or ['8*wait:400,shot'])).splitlines()[-1])
