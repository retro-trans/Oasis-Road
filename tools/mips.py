"""Static helpers for SLPS_018.99: disassemble, find address references, find callers."""
import os,struct,sys
from capstone import Cs,CS_ARCH_MIPS,CS_MODE_MIPS32,CS_MODE_LITTLE_ENDIAN
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
D=open(os.path.join(R,'work/source/files/SLPS_018.99'),'rb').read()
BASE=struct.unpack_from('<I',D,0x18)[0]-0x800
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32|CS_MODE_LITTLE_ENDIAN)
W=struct.unpack('<%dI'%(len(D)//4),D)
def dis(a,n=40):
    for i in range(n):
        w=W[(a-BASE)//4+i]; ins=next(md.disasm(struct.pack('<I',w),a+4*i),None)
        print('%08x %08x %s'%(a+4*i,w,(ins.mnemonic+' '+ins.op_str) if ins else '??'))
def callers(t):
    j=0x0c000000|((t>>2)&0x3ffffff); return [BASE+4*i for i,w in enumerate(W) if w==j]
def refs(t):
    """lui/addiu|ori|load|store pairs and data words equal to t"""
    out=[]
    for i,w in enumerate(W):
        if w==t: out.append((BASE+4*i,'word'))
        if w>>26==15:
            r=(w>>16)&31; hi=(w&0xffff)<<16
            for k in range(1,14):
                if i+k>=len(W): break
                x=W[i+k]
                if x>>26 in(9,13,32,33,35,36,37,40,41,43) and (x>>21)&31==r:
                    im=x&0xffff; im=im-0x10000 if im&0x8000 and x>>26!=13 else im
                    if (hi+im)&0xffffffff==t: out.append((BASE+4*(i+k),'code'))
    return sorted(set(out))
if __name__=='__main__':
    c=sys.argv[1]; a=int(sys.argv[2],16)
    if c=='dis': dis(a,int(sys.argv[3]) if len(sys.argv)>3 else 40)
    if c=='refs': print([(hex(x),y) for x,y in refs(a)])
    if c=='callers': print([hex(x) for x in callers(a)])
