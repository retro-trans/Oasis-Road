"""Dump every file of the source disc into work/source/files (never committed)."""
import os,json,sys
sys.path.insert(0,os.path.dirname(__file__))
from psxdisc import Disc
R=os.path.join(os.path.dirname(__file__),'..')
d=Disc(os.path.join(R,'Oasis Road (Japan).bin')); out=os.path.join(R,'work/source/files'); idx=[]
for e in d.walk():
    idx.append(e)
    if e['name'].endswith(('.STR','.DAT','.XA')): continue
    p=os.path.join(out,e['name']); os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'wb').write(d.read(e['lba'],e['size']))
json.dump(idx,open(os.path.join(R,'work/source/files.json'),'w'),indent=1)
