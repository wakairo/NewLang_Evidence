# p2227's generated cases: C with and without answers, numbers renamed
import sys,subprocess,os,glob
sys.path[:0]=['/tmp/p18']; from norm import norm
n=d=0
for f in sorted(glob.glob(sys.argv[1]+'/**/*.nl',recursive=True)):
    a,b=[subprocess.run(['/tmp/p18/pb/newlangc',f],capture_output=True,text=True,env={**os.environ,'NEWLANG_ANSWERS':x}) for x in('off','on')]
    n+=1
    if a.returncode!=b.returncode or norm(a.stdout)!=norm(b.stdout): d+=1; print(f,a.returncode,b.returncode)
print(n,'programs',d,'differ')
