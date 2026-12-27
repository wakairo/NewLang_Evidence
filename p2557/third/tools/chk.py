"""chk.py OLD NEW ROOT: every .nl, --check only; lists the changed verdicts."""
import subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
O,N,R=sys.argv[1:]
def r(c,f):
    a=subprocess.run([c,'--check',f],capture_output=True,text=True); return a.returncode,(a.stderr.split('[')+[''])[1].split(']')[0]
with ThreadPoolExecutor(3) as x:
    for f,a,b in x.map(lambda f:(f,r(O,f),r(N,f)),sorted(Path(R).rglob('*.nl'))):
        if a!=b: print(f.relative_to(R),a,b)
