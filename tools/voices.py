"""Transcribe the battle voice clips with the locally installed faster-whisper models (py -3.11, no network).
python: py -3.11 tools/voices.py <model>   -> work/source/av/voices_<model>.txt (source language, never committed)"""
import os,sys,glob,subprocess,time
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../work/source/av/')
CH={'00':3,'01':3,'02':4,'03':4,'04':1,'06':1,'07':4,'09':3,'10':4,'11':2,'13':3}
for f,n in CH.items():
    for i in range(n):
        w=R+'v%s_%d.wav'%(f,i)
        if not os.path.exists(w): subprocess.run(['ffmpeg','-v','error','-y','-i',R+f+'.xa','-map','0:%d'%i,'-ac','1','-ar','16000','-af','apad=pad_dur=0.5',w],check=True)
name=sys.argv[1]; t=time.time()
H=glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--'+name.replace('/','--')+'/snapshots/*')); path=H[0] if H else name
try: m=WhisperModel(path,device='cuda',compute_type='int8_float16')
except Exception as e: print('cpu:',str(e)[:80]); m=WhisperModel(path,device='cpu',compute_type='int8',cpu_threads=4)
def run():
    out=[]; print('model ready %.0fs'%(time.time()-t))
    for w in sorted(glob.glob(R+'v*.wav')):
        s,_=m.transcribe(w,language='ja',beam_size=5,condition_on_previous_text=False,initial_prompt=None,without_timestamps=False)
        out.append(os.path.basename(w)[1:-4]+' '+' '.join('[%.1f-%.1f p%.2f] %s'%(x.start,x.end,x.avg_logprob,x.text.strip()) for x in s)); print(out[-1])
    return out
try: o=run()
except RuntimeError as e: print('cpu:',str(e)[:80]); m=WhisperModel(path,device='cpu',compute_type='int8',cpu_threads=6); o=run()
open(R+'voices_'+name.replace('/','_')+'.txt','w',encoding='utf-8').write('\n'.join(o)); print('\n'.join(o)); print('%.0fs'%(time.time()-t))
