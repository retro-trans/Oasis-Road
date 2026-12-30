"""Variable-width font: Latin glyph data for FONT.BIN + renderer patches for SLPS_018.99.
See docs/vwf.md for the design."""
import os,struct
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
HERE=os.path.dirname(os.path.abspath(__file__))
SLOT=378            # first Greek glyph (JIS order); Greek+Cyrillic = 114 unused glyphs
MAXPX=14            # drawable columns of a 16x16 tile (the outline takes one on each side)
INK=(3,4,4,4,5,5,6,6,7,8,8)  # column 6/7 of the original gradient, top to bottom
CELL=12             # grid cell width of every text window
EXTRA={'_':(8,['.....']*0+['#####']),'#':(1,['.#.#.','.#.#.','#####','.#.#.','.#.#.','#####','.#.#.','.#.#.']),
 '<':(2,['...#','..#.','.#..','#...','.#..','..#.','...#']),'>':(2,['#...','.#..','..#.','...#','..#.','.#..','#...']),
 '~':(4,['.##..#','#..##.']),'@':(2,['.###.','#...#','#.###','#.#.#','#.###','#....','.###.'])}
def glyphs():
    g={}
    for ln in open(os.path.join(HERE,'font/latin.txt'),encoding='utf-8'):
        ln=ln.rstrip('\n')
        if ln.startswith('# space'): g[' ']=(int(ln.split()[2]),0,[]); continue
        if ln.startswith('# ') or not ln: continue
        c,top,rows=ln.split(' ',2); rows=rows.split('/'); g[c]=(len(rows[0])+1,int(top),rows)
    for c,(t,r) in EXTRA.items(): g.setdefault(c,(len(r[0])+1,t,r))
    return g
G=glyphs()
def width(s): return sum(G[c][0] for c in s)
def font_patch(font):
    font=bytearray(font); low=1
    for i in range(95):
        c=chr(32+i); rows=[0]*11
        if c in G:
            adv,top,rr=G[c]
            for k,r in enumerate(rr):
                y=max(top,low)+k-low     # the font has 12 rows, the game 11: brackets move down one
                if y>10: raise ValueError('glyph %r too low (%d)'%(c,y))
                rows[y]=int(r.replace('#','1').replace('.','0').ljust(11,'0'),2)<<5
            rows[0]|=adv
        else: rows[0]|=4
        struct.pack_into('>11H',font,(SLOT+i)*22,*rows)
    return bytes(font)
ASM_PRINT='''
.set noreorder
print:
 addiu $sp,$sp,-0x140
 sw $s0,0x18($sp)
 sw $s1,0x1c($sp)
 sw $s2,0x20($sp)
 sw $s3,0x24($sp)
 sw $s4,0x28($sp)
 sw $s5,0x2c($sp)
 sw $s6,0x30($sp)
 sw $ra,0x34($sp)
 move $s1,$a0
 move $s0,$a1
 move $s2,$a2
 move $s3,$a3
 lw $s4,0x150($sp)
 lui $s5,{SH}
 ori $s5,$s5,{SL}
 lbu $t4,25($s5)
 lbu $v0,0($s1)
 lbu $v1,2($s1)
 addiu $v0,$v0,-1
 or $v0,$v0,$v1
 bnez $v0,exit
 nop
 bnez $t4,noexp
 move $a1,$s0
 jal {EXPAND}
 addiu $a0,$sp,0x40
 addiu $s0,$sp,0x40
noexp:
 lh $t0,0x3c($s1)
 lh $t1,0x3e($s1)
 lw $t2,28($s5)
 lw $t3,32($s5)
 bne $t2,$s1,fresh
 sll $t1,$t1,16
 andi $t4,$t0,0xffff
 or $t4,$t4,$t1
 beq $t4,$t3,loop
 nop
fresh:
 addiu $t0,$t0,1
 sll $t1,$t0,1
 addu $t0,$t0,$t1
 sll $t0,$t0,2
 sw $t0,36($s5)
loop:
 lbu $v1,0($s0)
 addiu $v0,$zero,10
 beqz $v1,done
 addiu $t0,$zero,13
 beq $v1,$t0,newline
 nop
 bne $v1,$v0,char
 addiu $v0,$zero,1
newline:
 move $a0,$s1
 move $a1,$zero
 jal {ADV}
 addiu $a2,$zero,1
 sw $zero,36($s5)
 b loop
 addiu $s0,$s0,1
char:
 bne $v1,$v0,real
 nop
 b loop
 addiu $s0,$s0,1
real:
 jal {ADV2}
 nop
 lh $t0,0x3c($s1)
 nop
 bnez $t0,nowrap
 nop
 sw $zero,36($s5)
nowrap:
 sll $t1,$t0,1
 addu $t0,$t0,$t1
 sll $s6,$t0,2
 jal {BUILD}
 nop
 lw $t0,36($s5)
 move $a0,$s1
 subu $t1,$t0,$s6
 sw $t1,40($s5)
 move $a2,$s2
 move $a3,$s3
 addiu $a1,$zero,1
 bnez $v0,vwf
 sw $s4,0x10($sp)
 lbu $a1,0($s0)
 lbu $t2,1($s0)
 addiu $s0,$s0,2
 sll $a1,$a1,8
 or $a1,$a1,$t2
 ori $t3,$zero,0x8140
 bne $a1,$t3,draw
 addiu $v0,$t0,12
 addiu $v0,$s6,12
 slt $t4,$v0,$t0
 beqz $t4,draw
 nop
 b draw
 move $v0,$t0
vwf:
 addu $v0,$v0,$t0
draw:
 jal {PUT}
 sw $v0,36($s5)
 sw $zero,40($s5)
 lbu $t0,25($s5)
 nop
 beqz $t0,loop
 sb $zero,24($s5)
done:
 lhu $t0,0x3c($s1)
 lhu $t1,0x3e($s1)
 sw $s1,28($s5)
 sll $t1,$t1,16
 or $t0,$t0,$t1
 sw $t0,32($s5)
exit:
 move $v0,$s0
 lw $ra,0x34($sp)
 lw $s6,0x30($sp)
 lw $s5,0x2c($sp)
 lw $s4,0x28($sp)
 lw $s3,0x24($sp)
 lw $s2,0x20($sp)
 lw $s1,0x1c($sp)
 lw $s0,0x18($sp)
 jr $ra
 addiu $sp,$sp,0x140
'''
# a0=grid(kept by caller) ; advance one cell
ASM_ADV2='''
.set noreorder
 move $a0,$s1
 addiu $a1,$zero,1
 j {ADV}
 move $a2,$zero
'''
# greedy tile builder: s0=string (advanced), s5=state -> v0 = pixel advance, 0 = not Latin
ASM_BUILD='''
.set noreorder
 move $v0,$zero
 sw $zero,0($s5)
 sw $zero,4($s5)
 sw $zero,8($s5)
 sw $zero,12($s5)
 sw $zero,16($s5)
 sw $zero,20($s5)
 lw $t9,0x740($gp)
next:
 lbu $t0,0($s0)
 addiu $t7,$zero,1
 sltiu $t1,$t0,0x20
 bnez $t1,end
 sltiu $t1,$t0,0x80
 bnez $t1,got
 addiu $t0,$t0,-32
 addiu $t1,$t0,-98
 bnez $t1,end
 lbu $t0,1($s0)
 addiu $t7,$zero,2
 addiu $t1,$t0,-0x60
 sltiu $t2,$t1,26
 bnez $t2,got
 addiu $t0,$t0,-63
 addiu $t0,$t0,-1
 addiu $t1,$t0,-65
 sltiu $t2,$t1,26
 beqz $t2,end
 nop
got:
 addiu $t0,$t0,{SLOT}
 sll $t1,$t0,1
 addu $t2,$t1,$t0
 sll $t2,$t2,2
 subu $t2,$t2,$t0
 sll $t2,$t2,1
 addu $t2,$t2,$t9
 lbu $t3,1($t2)
 beqz $v0,fits
 andi $t3,$t3,0x1f
 addu $t4,$v0,$t3
 sltiu $t4,$t4,{MAXP2}
 beqz $t4,end
fits:
 move $t5,$s5
 addiu $t6,$s5,22
row:
 lbu $t0,0($t2)
 lbu $t1,1($t2)
 sll $t0,$t0,8
 andi $t1,$t1,0xe0
 or $t0,$t0,$t1
 srlv $t0,$t0,$v0
 lbu $t1,1($t5)
 lbu $t4,0($t5)
 or $t1,$t1,$t0
 sb $t1,1($t5)
 srl $t0,$t0,8
 or $t4,$t4,$t0
 sb $t4,0($t5)
 addiu $t5,$t5,2
 bne $t5,$t6,row
 addiu $t2,$t2,2
 addu $v0,$v0,$t3
 b next
 addu $s0,$s0,$t7
end:
 sltu $t0,$zero,$v0
 jr $ra
 sb $t0,24($s5)
'''
# glyph constructor: shift x by the pen delta
ASM_HOOKX='''
.set noreorder
 lui $t0,{SH}
 ori $t0,$t0,{SL}
 lw $t0,40($t0)
 lhu $t1,0xe($s1)
 move $v0,$s1
 addu $t1,$t1,$t0
 j 0x800c9cd0
 sh $t1,0xe($s1)
'''
# glyph renderer: use the composed tile
ASM_HOOKT='''
.set noreorder
 lui $t0,{SH}
 ori $t0,$t0,{SL}
 lbu $t1,24($t0)
 nop
 beqz $t1,plain
 nop
 move $a1,$t0
plain:
 j 0x800c3a30
 nop
'''
# typewriter window (0x8008b340 objects, s0): draw one tile per tick instead of two bytes
ASM_TYPE='''
.set noreorder
 addiu $sp,$sp,-0x20
 sw $ra,0x18($sp)
 lui $t0,{SH}
 ori $t0,$t0,{SL}
 addiu $t1,$zero,1
 sb $t1,25($t0)
 lw $a1,8($s0)
 lh $v0,0xe($s0)
 addiu $a2,$zero,3
 addu $a1,$a1,$v0
 addiu $a3,$zero,2
 sw $zero,0x10($sp)
 jal {PRINT}
 addiu $a0,$s0,0x50
 lui $t0,{SH}
 ori $t0,$t0,{SL}
 sb $zero,25($t0)
 lw $a1,8($s0)
 lw $ra,0x18($sp)
 subu $v0,$v0,$a1
 sh $v0,0xe($s0)
 jr $ra
 addiu $sp,$sp,0x20
'''
# typewriter window: expand the text while copying it into the window's buffer
ASM_COPY='''
.set noreorder
 lw $a0,8($s0)
 jal {EXPAND}
 move $a1,$s1
 lw $v0,8($s0)
 addiu $a0,$a0,-1
 subu $v0,$a0,$v0
 sh $v0,0xc($s0)
 j 0x8008baa8
 nop
'''
# dialogue window constructor: rows are 14 pixels apart
ASM_DLG='''
.set noreorder
 lw $t0,0x10($sp)
 addiu $sp,$sp,-0x20
 sw $t0,0x10($sp)
 sw $ra,0x1c($sp)
 jal 0x8008b340
 sw $a0,0x18($sp)
 lw $a0,0x18($sp)
 lw $ra,0x1c($sp)
 addiu $t0,$zero,14
 sh $t0,0x8a($a0)
 jr $ra
 addiu $sp,$sp,0x20
'''
# player name -> the eight-circle placeholder: trailing spaces become 0x01 (skipped by print)
ASM_NAME='''
.set noreorder
l:
 lhu $v0,0($v1)
 addiu $v1,$v1,-2
 bne $v0,$t6,put
 nop
 bnez $a3,st
 ori $v0,$zero,0x2020
 b st
 ori $v0,$zero,0x0101
put:
 addiu $a3,$zero,1
st:
 sh $v0,0($a2)
 bne $a2,$t0,l
 addiu $a2,$a2,-2
 j 0x8009c5e0
 addiu $t0,$t0,2
'''
ASM_NAME0='''
.set noreorder
 addiu $a2,$t0,14
 addiu $v1,$a1,14
 j {NAME}
 ori $t6,$zero,0x4081
'''
# byte-pair decoder: a1=source, a0=destination; table[code]=(left,right), (0,1)=Shift-JIS lead byte
ASM_EXPAND='''
.set noreorder
 lui $a3,{TH}
 ori $a3,$a3,{TL}
 move $t7,$sp
next:
 lbu $v0,0($a1)
 addiu $a1,$a1,1
proc:
 sll $t0,$v0,1
 addu $t0,$t0,$a3
 lbu $t1,0($t0)
 lbu $t2,1($t0)
 bnez $t1,pair
 nop
 sb $v0,0($a0)
 beqz $v0,done
 addiu $a0,$a0,1
 beqz $t2,single
 nop
 lbu $t0,0($a1)
 addiu $a1,$a1,1
 sb $t0,0($a0)
 addiu $a0,$a0,1
single:
 beq $sp,$t7,next
 nop
 lw $v0,0($sp)
 b proc
 addiu $sp,$sp,4
pair:
 addiu $sp,$sp,-4
 sw $t2,0($sp)
 b proc
 move $v0,$t1
done:
 jr $ra
 nop
'''
# victory voices: remember the subtitle of the clip that starts (a1 = file, a2 = channel) ...
ASM_VOICE='''
.set noreorder
 sll $t0,$a1,3
 sll $t1,$a2,1
 addu $t0,$t0,$t1
 lui $t1,{VH}
 addu $t1,$t1,$t0
 lhu $t0,{VL}-16($t1)
 lui $t1,{VH}
 j 0x800c0474
 sh $t0,{VL}+112($t1)
'''
# ... and show it in a popup of its own before the item / "You won!" message. Hooked into the victory steps
# (a0 = victory object, +0x38 = step). ASM_WON runs in place of the test for step 0, once, when the portrait has
# arrived: a pending subtitle opens the popup and sets step 4. ASM_WAIT runs every frame: in step 4 it waits for
# "popup just closed" (+4c5 clear, +4c6 set) and then goes on with the original step 0
ASM_WAIT='''
.set noreorder
 lw $v0,0x38($a0)
 addiu $t2,$zero,4
 bne $v0,$t2,old
 lw $a1,0xf0($gp)
 nop
 lbu $v0,0x4c5($a1)
 lbu $v1,0x4c6($a1)
 bnez $v0,wait
 nop
 beqz $v1,wait
 nop
 j 0x8005a8d4
 sw $zero,0x38($a0)
wait:
 j 0x8005a924
 nop
old:
 lbu $v1,0x16($a0)
 j 0x8005a8a8
 addiu $v0,$zero,1
'''
ASM_WON='''
.set noreorder
 lw $v0,0x38($a0)
 lui $t1,{VH}
 bnez $v0,leave
 addiu $t2,$zero,4
 lhu $t0,{VL}+112($t1)
 nop
 beqz $t0,go
 sh $zero,{VL}+112($t1)
 sw $t2,0x38($a0)
 lui $t2,0x8001
 or $t0,$t2,$t0
 addiu $sp,$sp,-0x28
 sw $t0,0x18($sp)
 move $a1,$a0
 jal 0x8005a098
 addiu $a0,$sp,0x10
 lw $a0,0xf0($gp)
 lw $a1,0x18($sp)
 addiu $a2,$sp,0x10
 move $a3,$zero
 jal 0x8008bde8
 addiu $a0,$a0,0x4c4
 addiu $sp,$sp,0x28
leave:
 j 0x8005a924
 nop
go:
 j 0x8005a8d4
 nop
'''
_ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
def asm(src,addr,**k):
    enc,_=_ks.asm(src.format(**k),addr); return bytes(enc)
# dead functions (no callers, no pointers) that receive the code
REGIONS=[(0x800c3818,0x800c3a30),(0x800c4100,0x800c4260),(0x800d1a4c,0x800d1d68)]
WONLEN=208
def patches(bpe=(),voice=0x80012000):
    """list of (address, bytes)"""
    P=[]; out={}
    S=0x800c3818; SHL=dict(SH=S>>16,SL=S&0xffff)          # 44 bytes of state first
    P.append((S,b'\0'*44)); cur=S+44
    ADV=0x800ca090; PUT=0x800ca2dc
    r2=REGIONS[1][0]
    b=asm(ASM_BUILD,r2,SLOT=SLOT,MAXP2=MAXPX+2); P.append((r2,b)); build=r2; r2+=len(b)
    a2=r2; b=asm(ASM_ADV2,a2,ADV=ADV); P.append((a2,b)); r2+=len(b)
    hx=r2; b=asm(ASM_HOOKX,hx,**SHL); P.append((hx,b)); r2+=len(b)
    ht=r2; b=asm(ASM_HOOKT,ht,**SHL); P.append((ht,b)); r2+=len(b)
    assert r2<=REGIONS[1][1],hex(r2)
    # third region: 512-byte pair table, decoder, name insertion
    tb=REGIONS[2][0]; T=bytearray(512)
    for c in list(range(0x81,0xa0))+list(range(0xe0,0xf0)): T[c*2+1]=1
    for c,(x,y) in bpe: T[c*2]=x; T[c*2+1]=y
    P.append((tb,bytes(T))); r3=tb+512
    ex=r3; b=asm(ASM_EXPAND,ex,TH=tb>>16,TL=tb&0xffff); P.append((ex,b)); r3+=len(b)
    nm=r3; b=asm(ASM_NAME,nm); P.append((nm,b)); r3+=len(b)
    assert r3<=REGIONS[2][1],hex(r3)
    pr=cur; b=asm(ASM_PRINT,pr,EXPAND=ex,ADV=ADV,ADV2=a2,BUILD=build,PUT=PUT,**SHL); P.append((pr,b)); cur+=len(b)
    P.append((0x8009c608,asm(ASM_NAME0,0x8009c608,NAME=nm)))
    assert cur<=REGIONS[0][1],hex(cur)
    # the body of the original print function is free now
    r4=0x800ca994; ty=r4; b=asm(ASM_TYPE,ty,PRINT=pr,**SHL); P.append((ty,b)); r4+=len(b)
    dl=r4; b=asm(ASM_DLG,dl); P.append((dl,b)); r4+=len(b)
    V=dict(VH=voice>>16,VL=voice&0xffff); assert V['VL']<0x7f00
    vo=r4; b=asm(ASM_VOICE,vo,**V); P.append((vo,b)); r4+=len(b)
    wa=voice+116; b=asm(ASM_WAIT,wa); P.append((wa,b)); wo=wa+len(b); b=asm(ASM_WON,wo,**V); P.append((wo,b)); assert wo+len(b)<=wa+WONLEN,wo+len(b)-wa; assert r4<=0x800caa70,hex(r4)
    P+= [(0x800598f0,asm('.set noreorder\n jal %d'%vo,0x800598f0)[:4]),(0x8005a8a0,asm('.set noreorder\n j %d\n nop'%wa,0x8005a8a0)),(0x8005a8c4,asm('.set noreorder\n j %d\n nop'%wo,0x8005a8c4)),
         (0x8008bd20,asm('.set noreorder\n addiu $v0,$zero,0xc0',0x8008bd20))]     # text buffer of the popup window (was 0x60)
    P+= [(0x8008f8cc,asm('.set noreorder\n addiu $v0,$zero,0xd00',0x8008f8cc)),   # text buffer of the dialogue window (was 0x8c0)
         (0x8008b70c,asm('.set noreorder\n jal %d\n nop\n j 0x8008b764\n nop'%ty,0x8008b70c)),
         (0x8008ba5c,asm(ASM_COPY,0x8008ba5c,EXPAND=ex)),
         (0x8008f884,asm('.set noreorder\n addiu $v0,$zero,3',0x8008f884)),
         (0x8008f8d4,asm('.set noreorder\n jal %d'%dl,0x8008f8d4)[:4])]
    w=lambda *x: struct.pack('<%dI'%len(x),*x)
    J=lambda t:0x08000000|(t>>2&0x3ffffff); JAL=lambda t:0x0c000000|(t>>2&0x3ffffff)
    P+= [(0x800ca98c,w(J(pr),0)),
         (0x800c9cc8,w(J(hx))),                             # delay slot keeps li v1,1
         (0x800c9bdc,w(JAL(ht))),
         (0x800c3b0c,w(0x28a20000|MAXPX)),                  # draw 14 columns instead of 11
         # ink colours: the original table is diagonal and 12 columns wide; make it vertical, 14 wide
         *[(0x800fac6c+r*16+1,bytes([INK[r-1]]*MAXPX)) for r in range(1,12)],
         # scrolling recomputes a glyph position from its cell: keep x, update y only
         (0x800ca1b8,asm('.set noreorder\n lhu $v0,0x1a($sp)\n nop\n nop\n sh $v0,0x10($s0)\n nop',0x800ca1b8)),
         (0x800c9d54,asm('.set noreorder\n lhu $v0,0x1a($sp)\n nop\n nop\n sh $v0,0x10($s0)\n nop',0x800c9d54)),
         # number printing: use the new print for its digit string so the pen carries over
         (0x800cabb8,asm('.set noreorder\n move $a0,$s1\n move $a1,$s0\n move $a2,$s3\n move $a3,$s4\n addiu $s2,$zero,1\n jal %d\n sw $s2,0x10($sp)\n j 0x800cac50\n nop'%pr,0x800cabb8))]
    # dialogue window (0x8008afcc): 16x2 cells of 12x16 -> 16x3 cells of 12x14
    P+= [(0x8008afe0,asm('.set noreorder\n lui $v0,14\n ori $v0,$v0,12\n sw $v0,0x30($sp)',0x8008afe0)),
         (0x8008b004,asm('.set noreorder\n addiu $v0,$zero,3\n sh $v0,0x2a($sp)',0x8008b004))]
    info=dict(print=hex(pr),end1=hex(cur),end2=hex(r2),end3=hex(r3)); return P,info
def cells(s):
    """simulate the tile builder on one line -> list of (text, advance)"""
    out=[];cur='';x=0
    for c in s:
        a=G[c][0]
        if x and x+a>=MAXPX+2: out.append((cur,x)); cur='';x=0
        cur+=c;x+=a
    if cur: out.append((cur,x))
    return out
if __name__=='__main__':
    P,i=patches(); print(i); [print(hex(a),len(b)) for a,b in P]
    s="The quick brown fox jumps over the lazy"; print(width(s),[c for c in cells(s)],len(cells(s)))
    print(sorted((G[c][0],c) for c in G)[-8:], [(c,G[c][1],G[c][1]+len(G[c][2])) for c in 'gjpqy,;Q()'])
