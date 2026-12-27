# compile to C and run every accepted program with sanitizers
import subprocess,sys,os,tempfile
from concurrent.futures import ThreadPoolExecutor
n=sys.argv[1]
def run(f):
    with tempfile.TemporaryDirectory() as d:
        c=d+'/a.c'; p=subprocess.run([n,'--emit-c17-to',c,f],capture_output=True,text=True)
        if p.returncode: return f,'EMIT '+(p.stderr or p.stdout)[:200]
        q=subprocess.run(['gcc-14','-std=c17','-w','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all',c,'-o',d+'/a'],capture_output=True,text=True)
        if q.returncode: return f,'CC '+q.stderr[:200]
        r=subprocess.run([d+'/a'],capture_output=True,text=True,timeout=20)
        return f,(None if r.returncode==0 else f'RUN {r.returncode} '+r.stderr[:300])
bad=0;fs=[l.strip() for l in sys.stdin]
with ThreadPoolExecutor(4) as x:
    for f,r in x.map(run,fs):
        if r: bad+=1; print(f,r)
print('bad',bad,'of',len(fs))
