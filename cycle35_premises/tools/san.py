import sys,subprocess,collections; sys.path.insert(0,'/tmp/f35e/f2665'); K=sys.argv[1]; S=sys.argv[2:]; sys.argv=['x',K]; import stage35
from concurrent.futures import ThreadPoolExecutor as E
C=collections.Counter()
def one(t):
    a=b'' ; rc=[]
    for m in ([],['--audit-summaries']):
        try: q=subprocess.run([K,*m,'/dev/stdin'],input=t[1].encode(),capture_output=True,timeout=120)
        except subprocess.TimeoutExpired: return t[0],'timeout',''
        if b'Sanitizer' in q.stderr or b'runtime error' in q.stderr or q.returncode not in (0,3,4): return t[0],'BAD',q.stderr[:600].decode(errors='replace')
        rc.append(q.returncode)
    return t[0],rc[0],''
def L(w):
    if w.startswith('list:'): _,p,k=w.split(':'); return [(f,open(f).read()) for f in open(p).read().split('\n')[::int(k)] if f]
    return stage35.load(w)
for w in S:
    with E(4) as ex:
        for n,r,e in ex.map(one,L(w)):
            C[w.split(':')[0],r]+=1
            if r in('BAD','timeout'): print(n,r,e)
print(C)
