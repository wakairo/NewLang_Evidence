import subprocess,sys,json,collections as C
from concurrent.futures import ThreadPoolExecutor
N,R,L=sys.argv[1:4]
def one(f):
    try: r=subprocess.run([N,'--audit-summaries',f],cwd=R,capture_output=True,text=True,errors='replace',timeout=6)
    except subprocess.TimeoutExpired: return f,[]
    return f,[json.loads(l) for l in r.stdout.split('\n') if l.startswith('{"call"')]
k=C.Counter(); sites=C.defaultdict(set); ex={}
with ThreadPoolExecutor(4) as p:
    for f,rows in p.map(one,open(L).read().split()):
        for x in rows:
            s=x['skipped'] or '比べた'; k[s]+=1; sites[s].add((f,x['from'],x['at'])); ex.setdefault(s,f+':'+x['call'])
for s,v in k.most_common(): print(v,len(sites[s]),s,ex[s],sep='\t')
