import subprocess,os,collections
from concurrent.futures import ThreadPoolExecutor
N='/tmp/nb/newlangc'; F=['/tmp/n/tests/p2430/carry.nl','/tmp/ev/a/r4-sum-join.nl','/tmp/ev/a/r9-place.nl','/tmp/ev/a/r5-ret.nl']
def run(p,k):
    e=dict(os.environ,LD_PRELOAD='/tmp/fail.so',FAIL_COUNT='1',FAIL_AT=str(k)); return subprocess.run([N,p],capture_output=True,text=True,env=e,timeout=60)
for p in F:
    b=run(p,-1); n=int(b.stderr.split('N=')[-1]); st=max(1,n//2500)
    def j(k):
        q=run(p,k); 
        if q.returncode==0: return 'ok-same' if q.stdout==b.stdout else 'DIFF%d'%k
        if q.returncode<0: return 'CRASH%d'%k
        return f'rc{q.returncode}'+(' OUT' if q.stdout else '')+' '+(q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else q.stderr[:60])
    with ThreadPoolExecutor(4) as ex: print(os.path.basename(p),b.returncode,n,'step',st,collections.Counter(ex.map(j,range(1,n+1,st))).most_common(12),flush=True)
