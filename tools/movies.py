"""Cut the raw movie / voice sectors out of the disc and make contact sheets.  python tools/movies.py
work/source/av/*.str|xa (raw 2352-byte sectors, readable by ffmpeg), work/source/av/<movie>.png (one frame every 2 s)"""
import sys,os,json,glob,subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=os.path.join(R,'work/source/av/')
disc=[p for p in glob.glob(R+'/*.bin')][0]; L=json.load(open(R+'/work/source/files.json'))
def cut(e):
    n=os.path.basename(e['name']).lower(); p=O+n
    if not os.path.exists(p):
        with open(disc,'rb') as f: f.seek(e['lba']*2352); open(p,'wb').write(f.read(e['size']//2048*2352))
    if n.endswith('.str') and not os.path.exists(O+n[:-4]+'.png'):
        subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',p,'-vf','fps=1/2,scale=200:-1,tile=8x7','-frames:v','1',O+n[:-4]+'.png'])
    r=subprocess.run(['ffprobe','-v','error','-show_entries','stream=index,codec_name,width,height,sample_rate,channels,duration,r_frame_rate','-of','compact',p],capture_output=True,text=True)
    return n+'\n'+r.stdout+r.stderr[:300]
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    want=[e for e in L if e['name'].startswith('MOVIE/') or e['name'].startswith('SOUND/') and 'BGM' not in e['name']]
    with ThreadPoolExecutor(4) as x: print('\n'.join(x.map(cut,want)))
