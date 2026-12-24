# emit C with every path as the primary one; all texts must be equal
import sys,subprocess,os,tempfile,glob
from concurrent.futures import ThreadPoolExecutor
N='/home/user/w/b2/newlangc'
def one(f):
    texts={};
    for k in range(17):
        d=tempfile.mktemp(suffix='.c')
        r=subprocess.run([N,'--emit-c17-to',d,f],capture_output=True,env={**os.environ,'NLPRIMARY':str(k)})
        if r.returncode==77: break
        t=open(d).read() if os.path.exists(d) else 'FAIL '+r.stderr.decode()[-200:]
        if os.path.exists(d): os.remove(d)
        if b'SPLIT' not in r.stderr: return f,'joined' if not t.startswith('FAIL') else 'rejected',0
        texts.setdefault(t,[]).append(k)
    return f,('same' if len(texts)==1 else 'DIFFER') if not any(t.startswith('FAIL') for t in texts) else 'FAIL',texts
fs=[l.strip() for l in sys.stdin]
import collections;C=collections.Counter()
for f,s,t in ThreadPoolExecutor(4).map(one,fs):
    C[s]+=1
    if s in('DIFFER','FAIL'): print(f,s,[(v,k[:60] if k.startswith('FAIL') else len(k)) for k,v in t.items()])
print(dict(C))
