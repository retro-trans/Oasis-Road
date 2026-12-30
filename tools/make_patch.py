"""python tools/make_patch.py <version>      -> work/output/Oasis Road (English v<version>).xdelta
Makes the patch from the original image to the build, applies it to a clean copy and compares checksums.
Needs xdelta3 (set XDELTA3, or have it on the PATH)."""
import hashlib,os,shutil,subprocess,sys
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); v=sys.argv[1]; os.makedirs(os.path.join(R,'work/emulator'),exist_ok=True)
X=os.environ.get('XDELTA3') or shutil.which('xdelta3') or sys.exit('xdelta3 not found: set XDELTA3')
src=os.path.join(R,'Oasis Road (Japan).bin'); new=os.path.join(R,'work/output/Oasis Road (English v%s).bin'%v); out=new[:-3]+'xdelta'; chk=os.path.join(R,'work/emulator/patched.bin')
def sha(p):
    h=hashlib.sha1()
    with open(p,'rb') as f:
        while b:=f.read(1<<24): h.update(b)
    return h.hexdigest()
assert sha(src)=='e006754bd69d76f40ff423738c6e79abf8d5e2d7','the source image is not the known one'
subprocess.run([X,'-f','-9','-S','djw','-B','67108864','-A','-e','-s',src,new,out],check=True)      # -A: no file names in the header
subprocess.run([X,'-f','-d','-B','67108864','-s',src,out,chk],check=True); a,b=sha(new),sha(chk); os.remove(chk)
print('%s: %d bytes'%(os.path.basename(out),os.path.getsize(out))); print('build sha1 ',a); print('patched    ',b); sys.exit(a!=b)
