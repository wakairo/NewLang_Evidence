# pair.py OUTDIR-GLOB BASE NEW : time of the programs that both refuse
import glob,sys,subprocess,resource
from multiprocessing import Pool
F=sorted(glob.glob(sys.argv[1])); V=sys.argv[2:]
def run(f):
    o=[]
    for v in V:
        a=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
        q=subprocess.run(['/tmp/m/'+v,'--check',f],capture_output=True,text=True)
        o.append((q.returncode,resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-a,q.stderr))
    return f,o
with Pool(4) as p: X=p.map(run,F)
b=[x for x in X if all(o[0] for o in x[1])]
print(len(X),'both refuse',len(b),[round(sum(x[1][k][1] for x in b),2) for k in range(len(V))],'diag differs',sum(x[1][0][2]!=x[1][-1][2] for x in b),'lost',sum(x[1][0][0]==0!=x[1][-1][0] for x in X),'new',sum(x[1][0][0]!=0==x[1][-1][0] for x in X))
for x in sorted(b,key=lambda x:x[1][0][1]-x[1][-1][1])[:5]: print(x[0][-30:],[round(o[1],3) for o in x[1]],x[1][0][2][:140])
import collections,re
C=collections.defaultdict(lambda:[0]*(1+len(V)))
for f,o in b:
    c=re.search(r'\[(.*?)\]',o[0][2]).group(1); C[c][0]+=1
    for k in range(len(V)): C[c][k+1]+=o[k][1]
for c,v in sorted(C.items(),key=lambda x:-x[1][-1])[:12]: print(c,[round(z,2) for z in v])
