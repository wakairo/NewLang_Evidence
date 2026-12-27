import sys,os,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
N=sys.argv[1]; F=[d+'/'+f for d in sys.argv[2:] for f in sorted(os.listdir(d)) if f.endswith('.nl')]
def go(f):
    q=subprocess.run([N,'--check',f],capture_output=True,text=True,errors='replace',env={**os.environ,'SHOWSHARE':'1'},timeout=300); q2=subprocess.run([N,f],capture_output=True,text=True,errors='replace',timeout=300) if not q.returncode else q
    return f,'SHARED\n' in q.stderr,'SHARED-CHANGED' in q.stderr+q2.stderr
C=collections.Counter()
with ThreadPoolExecutor(4) as ex:
    for f,a,b in ex.map(go,F):
        C['本']+=1; C['共有した']+=a; C['変わった']+=b
        if b and C['変わった']<5: print(f)
print(C)
