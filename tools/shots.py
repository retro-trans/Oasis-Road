"""Contact sheet of the last N emulator frames.  python tools/shots.py N [columns]  -> work/ui/sheet.png"""
from PIL import Image
import glob,os,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../work/ui/'); n=int(sys.argv[1]); c=int(sys.argv[2]) if len(sys.argv)>2 else 3
f=sorted(glob.glob(R+'shots/*.png'),key=os.path.getmtime)[-n:]; s=Image.new('RGB',(320*c,240*((len(f)+c-1)//c)))
for k,i in enumerate(f): s.paste(Image.open(i).convert('RGB').resize((320,240)),(k%c*320,k//c*240))
s.save(R+'sheet.png')
