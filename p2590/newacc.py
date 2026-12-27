import json,os,glob,collections
R=[json.loads(l) for l in open('/tmp/m/out23')]
print(R[0])
S={}
for f in glob.glob('/tmp/m/sets/*.jsonl'):
    S[os.path.basename(f).removesuffix('.jsonl')]=[json.loads(l) for l in open(f)]
c=collections.Counter(); 
for r in R:
    if r['exit']!=0 and r['new_exit']==0:
        st=r.get('set'); i=r['n']
        d=S[st][i]; e={k:v for k,v in d.items() if k not in ('source',)}; 
        c[st,json.dumps(e)[:160]]+=1
for k,v in c.items(): print(v,k)
