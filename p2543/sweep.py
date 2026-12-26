"""sweep.py OLD NEW [DIR...]: verdicts of CHECK and C17 on every .nl, that changed"""
import subprocess,sys,re,collections,glob,time
from concurrent.futures import ThreadPoolExecutor as E
T='/home/user/NewLang_Compiler/';A,B=sys.argv[1:3]
F=[T+f for f in subprocess.run(['git','-C',T,'ls-files','*.nl'],capture_output=True,text=True).stdout.split()]
for d in sys.argv[3:]:F+=glob.glob(d+'/**/*.nl',recursive=True)
def v(b,f):
    r=[]
    for m in(['--check'],[]):
        q=subprocess.run([b,*m,f],capture_output=True);c=re.findall(rb'\w+\)\[([^]]+)\]',q.stderr);r.append('ok' if not q.returncode else c[0].decode() if c else str(q.returncode))
    return tuple(r),re.sub(rb'sources \w+',b'',q.stdout)
def one(f):return f,v(A,f),v(B,f)
with E(4) as e:R=list(e.map(one,F))
C=collections.defaultdict(list)
for f,a,b in R:
    if a[0]!=b[0]:C[a[0],b[0]].append(f.replace(T,''))
print(len(R),'same verdict',sum(a[0]==b[0] for _,a,b in R),'of these other C',sum(a[0]==b[0] and a[1]!=b[1] for _,a,b in R))
for k,l in C.items():print(len(l),*k,l[:6])
