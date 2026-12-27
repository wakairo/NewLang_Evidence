import json,sys,collections
R=[json.loads(l) for l in open(sys.argv[1])]
print(R[0].keys())
c=collections.Counter((r['exit'],r['new_exit'],*r['codes']) for r in R if not r['same'])
for k,v in c.most_common(30): print(v,k)
lost=[r for r in R if r['exit']==0 and r['new_exit']!=0]; print('lost',len(lost)); 
for r in lost[:40]: print({k:(v if not isinstance(v,str) else v[:100]) for k,v in r.items()})
t=[(k,sum(r[k] for r in R)) for k in R[0] if isinstance(R[0][k],float)]; print(t)
