import sys,json,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
B,L,step=sys.argv[1],sys.argv[2],int(sys.argv[3])
F=[l.split('\t')[0].strip() for l in open(L)][::step]
def one(f):
    r=subprocess.run([B,'--audit-summaries',f],capture_output=True,text=True)
    D=collections.defaultdict(list)
    for l in r.stdout.split('\n'):
        if '"premises_held"' in l:
            x=json.loads(l); D[x['call'],x['from'],x['at']].append(x)
    return [(f,k,v[-1].get('refused'),v[-1]['premises_open'],[q for q in v[-1].get('premises_not_held',[]) if q[1]!='open'][:1]) for k,v in D.items() if not any(x['passed'] for x in v)]
C=collections.Counter(); E={}
with ThreadPoolExecutor(4) as p:
    for rows in p.map(one,F):
        for f,k,c,o,q in rows:
            key=(c,'名指し' if q else '分からない' if o else '全部満たすのに断る'); C[key]+=1; E.setdefault(key,(f,k))
for k,v in C.most_common(): print(v,k,E[k])
