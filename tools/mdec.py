"""PlayStation MDEC bitstream version 3: decode a frame to coefficients (with the bit range of each macroblock),
to pixels, and re-encode single macroblocks. Everything else in a frame is copied bit for bit."""
import struct,numpy as np
B14='''0,1 11|1,1 011|0,2 0100|2,1 0101|0,3 00101|3,1 00111|4,1 00110|1,2 000110|5,1 000111|6,1 000101|7,1 000100|0,4 0000110
2,2 0000100|8,1 0000111|9,1 0000101|0,5 00100110|0,6 00100001|1,3 00100101|3,2 00100100|10,1 00100111|11,1 00100011
12,1 00100010|13,1 00100000|0,7 0000001010|1,4 0000001100|2,3 0000001011|4,2 0000001111|5,2 0000001001|14,1 0000001110
15,1 0000001101|16,1 0000001000|0,8 000000011101|0,9 000000011000|0,10 000000010011|0,11 000000010000|1,5 000000011011
2,4 000000010100|3,3 000000011100|4,3 000000010010|6,2 000000011110|7,2 000000010101|8,2 000000010001|17,1 000000011111
18,1 000000011010|19,1 000000011001|20,1 000000010111|21,1 000000010110|0,12 0000000011010|0,13 0000000011001
0,14 0000000011000|0,15 0000000010111|1,6 0000000010110|1,7 0000000010101|2,5 0000000010100|3,4 0000000010011
5,3 0000000010010|9,2 0000000010001|10,2 0000000010000|22,1 0000000011111|23,1 0000000011110|24,1 0000000011101
25,1 0000000011100|26,1 0000000011011|6,3 0000000000010100|11,2 0000000000011010|12,2 0000000000011001
13,2 0000000000011000|14,2 0000000000010111|15,2 0000000000010110|16,2 0000000000010101|27,1 0000000000011111
28,1 0000000000011110|29,1 0000000000011101|30,1 0000000000011100|31,1 0000000000011011'''
ENC={}
for x in B14.replace('\n','|').split('|'):
    k,c=x.split(' '); ENC[tuple(map(int,k.split(',')))]=c
for i in range(16): ENC[(0,16+i)]='000000000'+format(31-i,'05b')
for i in range(9): ENC[(0,32+i)]='0000000000'+format(24-i,'05b')
for i in range(7): ENC[(1,8+i)]='0000000000'+format(31-i,'05b')
for i in range(4): ENC[(1,15+i)]='00000000000'+format(19-i,'05b')
DEC={c:k for k,c in ENC.items()}; DEC['10']='E'; DEC['000001']='X'
T16=[None]*65536
for c,k in DEC.items():
    n=len(c); b=int(c,2)<<(16-n)
    for i in range(1<<(16-n)): assert T16[b+i] is None; T16[b+i]=(k,n)
DCL=['100','00','01','101','110','1110','11110','111110','1111110']; DCC=['00','01','10','110','1110','11110','111110','1111110','11111110']
Q=np.array([2,16,19,22,26,27,29,34,16,16,22,24,27,29,34,37,19,22,26,27,29,34,34,38,22,22,26,27,29,34,37,40,22,26,27,29,32,35,40,48,
 26,27,29,32,35,40,48,58,26,27,29,34,38,46,56,69,27,29,35,38,46,56,69,83],float)
ZZ=[0,1,8,16,9,2,3,10,17,24,32,25,18,11,4,5,12,19,26,33,40,48,41,34,27,20,13,6,7,14,21,28,35,42,49,56,57,50,43,36,29,22,15,23,30,37,44,51,58,59,52,45,38,31,39,46,53,60,61,54,47,55,62,63]
C=np.array([[np.cos((2*x+1)*u*np.pi/16)*(np.sqrt(.125) if u==0 else .5) for x in range(8)] for u in range(8)])
def bits(d): return ''.join(format(w,'016b') for w in struct.unpack('<%dH'%(len(d)//2),d[:len(d)//2*2]))
def unbits(s): s+='0'*(-len(s)%16); return struct.pack('<%dH'%(len(s)//16),*[int(s[i:i+16],2) for i in range(0,len(s),16)])
class Frame:
    def __init__(s,d,w=304,h=160):
        s.count,s.magic,s.q,s.ver=struct.unpack_from('<4H',d); assert s.magic==0x3800 and s.ver==3
        s.w,s.h=w,h; b=bits(d[8:])+'0'*32; s.b=b; p=0; s.mb=[]; s.blk=[]; pred=[0,0,0]; ncode=0
        for m in range(w//16*(h//16)):
            a=p; mb=[]
            for k in range(6):
                T,c=(DCC,k) if k<2 else (DCL,2)
                n=next(i for i,x in enumerate(T) if b.startswith(x,p)); p+=len(T[n])
                if n:
                    v=int(b[p:p+n],2); p+=n
                    if not v>>(n-1): v-=(1<<n)-1
                    pred[c]+=v*4
                L=[(0,pred[c])]
                while 1:
                    k2,n=T16[int(b[p:p+16],2)]; p+=n
                    if k2=='E': break
                    if k2=='X':
                        r=int(b[p:p+6],2); l=int(b[p+6:p+16],2); p+=16; l-=1024*(l>>9)
                    else: r,l=k2; l=-l if b[p]=='1' else l; p+=1
                    L.append((r,l))
                ncode+=len(L)+1; mb.append(L)
            s.mb.append((a,p)); s.blk.append(mb)
        s.end=p; s.ncode=ncode
    def coef(s,L):
        a=np.zeros(64); a[0]=L[0][1]*2; i=0
        for r,l in L[1:]:
            i+=r+1; z=ZZ[i]; a[z]=l*Q[z]*s.q/8
        return a.reshape(8,8)
    def planes(s,m): return [C.T@s.coef(L)@C for L in s.blk[m]]
    def image(s):
        Y=np.zeros((s.h,s.w)); U=np.zeros((s.h//2,s.w//2)); V=U.copy()
        for m in range(len(s.blk)):
            x,y=m//(s.h//16),m%(s.h//16); cr,cb,a,b,c,d=s.planes(m)
            V[y*8:y*8+8,x*8:x*8+8]=cr; U[y*8:y*8+8,x*8:x*8+8]=cb; Y[y*16:y*16+16,x*16:x*16+16]=np.block([[a,b],[c,d]])
        return Y+128,U,V
    def quant(s,px,drop=0.0):
        f=(C@px@C.T).reshape(64); L=[(0,int(np.clip(round(f[0]/8),-128,127))*4)]; run=0
        for z in ZZ[1:]:
            v=f[z]/(Q[z]*s.q/8); l=int(np.sign(v)*int(abs(v)+.5-drop)); l=max(-511,min(511,l))
            if l: L.append((run,l)); run=0
            else: run+=1
        return L
    def encode(s,new):
        """new: {macroblock: 6 run-level lists} -> (frame data, code count)"""
        out=[]; pred=[0,0,0]; opred=[0,0,0]; n=0
        for m,mb in enumerate(s.blk):
            old=[mb[0][0][1],mb[1][0][1],mb[5][0][1]]; use=new.get(m,mb)
            n+=sum(len(L)+1 for L in use)
            if m not in new and pred==opred: out.append(s.b[s.mb[m][0]:s.mb[m][1]])
            else:
                for k,L in enumerate(use):
                    T,c=(DCC,k) if k<2 else (DCL,2); d=(L[0][1]-pred[c])//4; assert (L[0][1]-pred[c])%4==0; pred[c]=L[0][1]
                    z=abs(d).bit_length(); out.append(T[z])
                    if z: out.append(format(d if d>0 else d+(1<<z)-1,'0%db'%z))
                    for r,l in L[1:]:
                        c2=ENC.get((r,abs(l)))
                        out.append(c2+('1' if l<0 else '0') if c2 else '000001'+format(r,'06b')+format(l&1023,'010b'))
                    out.append('10')
            pred=[use[0][0][1],use[1][0][1],use[5][0][1]]; opred=old
        return ''.join(out),n
def frames(d):
    """raw 2352-byte sectors -> {frame number: [sector index,...]}"""
    F={}
    for i in range(len(d)//2352):
        p=i*2352+24
        if d[p:p+4]==b'\x60\x01\x01\x80': F.setdefault(struct.unpack_from('<I',d,p+8)[0],[]).append(i)
    return F
def demux(d,L): return b''.join(d[i*2352+56:i*2352+2072] for i in L)
