"""Byte-pair compression of dialogue text. Codes are bytes that never start a character in this game's text."""
from collections import Counter
CODES=[c for c in range(2,0x20) if c not in(10,13)]+[0x7f,0x80]+list(range(0xa0,0xe0))+list(range(0xf0,0x100))
def train(texts,n=len(CODES)):
    """texts: ASCII parts (list of bytes).  returns [(a,b)] for CODES in order"""
    seqs=[list(t) for t in texts]; tab=[]
    for code in CODES[:n]:
        c=Counter()
        for s in seqs:
            prev=None
            for i in range(len(s)-1):
                p=(s[i],s[i+1])
                if p==prev: prev=None; continue       # do not count overlaps such as "aaa"
                c[p]+=1; prev=p
        if not c: break
        best,k=max(c.items(),key=lambda x:(x[1],x[0]))
        if k<2: break
        tab.append(best); a,b=best
        for s in seqs:
            if a not in s: continue
            i=0;j=0;L=len(s)
            while i<L:
                if s[i]==a and i+1<L and s[i+1]==b: s[j]=code;i+=2
                else: s[j]=s[i];i+=1
                j+=1
            del s[j:]
    return tab
def pack(b,tab):
    """compress the single-byte parts of a string; Shift-JIS pairs and 0x01 / newline stay as they are"""
    toks=[]; i=0
    while i<len(b):
        c=b[i]
        if 0x81<=c<=0x9f or 0xe0<=c<=0xef: toks.append(b[i:i+2]); i+=2
        else: toks.append(c); i+=1
    for code,(x,y) in zip(CODES,tab):
        if x not in toks: continue
        i=0; o=[]
        while i<len(toks):
            if i+1<len(toks) and toks[i]==x and toks[i+1]==y: o.append(code); i+=2
            else: o.append(toks[i]); i+=1
        toks=o
    return b''.join(bytes([t]) if isinstance(t,int) else t for t in toks)
def unpack(b,tab):
    m=dict(zip(CODES,tab)); out=bytearray(); i=0
    def put(c):
        if c in m: put(m[c][0]); put(m[c][1])
        else: out.append(c)
    while i<len(b):
        c=b[i]
        if 0x81<=c<=0x9f or 0xe0<=c<=0xef: out+=b[i:i+2]; i+=2
        else: put(c); i+=1
    return bytes(out)
