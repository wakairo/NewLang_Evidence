import json,subprocess,sys,collections
from multiprocessing import Pool
def go(z):
    r=[]
    for c in ('old','new'):
        p=subprocess.run([f'/tmp/m/{c}/newlangc','--check','/dev/stdin'],input=z,capture_output=True,text=True); r.append((p.returncode,(p.stderr.split('[')+[''])[1].split(']')[0]))
    return z,*r
if __name__=='__main__':
  for f in sys.argv[1:]:
    Z=[json.loads(l)['source'] for l in open(f)]
    with Pool(4) as p: R=p.map(go,Z,8)
    L=[x for x in R if (x[1][0]==0)!=(x[2][0]==0)]; print(f,len(Z),'accepted',sum(x[1][0]==0 for x in R),'changed',len(L),'codes',collections.Counter((x[1],x[2]) for x in R if x[1]!=x[2])); json.dump(L,open(f+'.lost','w'))
