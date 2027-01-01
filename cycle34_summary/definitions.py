import subprocess,sys,json,collections as C
from concurrent.futures import ThreadPoolExecutor
N,L=sys.argv[1:3]
def one(f):
    r=subprocess.run([N,'--audit-summaries',f],capture_output=True,text=True,errors='replace',timeout=60)
    return f,r.returncode,[json.loads(l) for l in r.stdout.splitlines() if '"definition"' in l]
n=C.Counter();w=C.defaultdict(list)
with ThreadPoolExecutor(4) as p:
    for f,rc,rows in p.map(one,open(L).read().split()):
        if rc: n['not accepted']+=1; continue
        for r in rows:
            k=('bodies' if r['decided']=='bodies' else 'partly' if r.get('opened') else r['decided']); n[k]+=1
            if k in('bodies','partly'): w[k,r['opened'] if r['opened']!='a definition of the unit needs every body' else 'ALL'].append(f+':'+r['definition']+'@'+str(r.get('place')))
print(n)
for k,v in sorted(w.items(),key=lambda x:-len(x[1])): print(len(v),*k,*v[:4],sep='\t')
