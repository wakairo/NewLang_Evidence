import json,subprocess,os,sys,resource
from multiprocessing import Pool
V=sys.argv[1:]
def run(e,t):
    a=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    q=subprocess.run([e,'--check','/dev/stdin'],input=t,capture_output=True,text=True)
    return q.returncode,q.stderr,resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-a
def go(t):return [run(v,t) for v in V]
R=[json.loads(l) for l in open('/tmp/m/o30.jsonl')]
R=[r for r in R if r['exit']!=0]
S={};Z=[]
for r in R:
    s=r['set']
    if s not in S:S[s]=open(f'/tmp/m/sets/{s}.jsonl').read().split('\n')
    Z.append(json.loads(S[s][r['n']])['source'])
with Pool(4) as p:X=p.map(go,Z,16)
for k,v in enumerate(V):
    print(v,'accepted',sum(x[k][0]==0 for x in X),'time',round(sum(x[k][2] for x in X),1),'msgdiff',sum(x[k][0]!=0 and x[k][:2]!=x[0][:2] for x in X),'max',max(x[k][2] for x in X))
for nm,g in (("refused",[x for x in X if x[-1][0]]),("new",[x for x in X if not x[-1][0]])):print(nm,len(g),[round(sum(x[k][2] for x in g),1) for k in range(len(V))])
q=sorted((x[-1][2]/max(x[0][2],.002) for x in X if x[-1][0]));print('ratio',[round(q[int(f*(len(q)-1))],2) for f in(.5,.9,.99,1)])
print('slowest added',sorted(((round(x[-1][2]-x[0][2],3),round(x[0][2],3)) for x in X),reverse=True)[:10])
