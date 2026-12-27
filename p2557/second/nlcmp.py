"""nlcmp.py OLD NEW ROOT: every .nl, --check and the emitted C, two compilers."""
import subprocess,sys,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
O,N,R=sys.argv[1:]
F=sorted(Path(R).rglob('*.nl'))
def r(c,f):
    a=subprocess.run([c,'--check',f],capture_output=True);b=subprocess.run([c,f],capture_output=True);return a.returncode,a.stderr,b.returncode,b.stdout,b.stderr
def one(f): return f,r(O,f),r(N,f)
n=0
with ThreadPoolExecutor(2) as x:
    for f,a,b in x.map(one,F):
        if a!=b: n+=1;print(f.relative_to(R),a[0],b[0],a[2],b[2],a[1][-90:],b[1][-90:],'C differs' if a[3]!=b[3] else '')
print(len(F),'files',n,'differ')
