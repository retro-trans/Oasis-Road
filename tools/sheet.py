"""sheet.py out.png in1.png in2.png ... : tile screenshots (4 per row) for review."""
import sys
from PIL import Image
ims=[Image.open(p).convert('RGB').resize((320,240)) if Image.open(p).width in(320,640) else Image.open(p).convert('RGB') for p in sys.argv[2:]]
c=min(4,len(ims)); W=max(i.width for i in ims); H=max(i.height for i in ims)
o=Image.new('RGB',(W*c,H*((len(ims)+c-1)//c)))
for k,i in enumerate(ims): o.paste(i,(k%c*W,k//c*H))
o.save(sys.argv[1])
