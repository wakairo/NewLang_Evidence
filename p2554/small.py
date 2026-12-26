import json,subprocess,sys,collections
from multiprocessing import Pool
def go(z):
    r=[]
    for c in ('new','cs'):
        p=subprocess.run([f'/tmp/m/{c}/newlangc','--check','/dev/stdin'],input=z,capture_output=True,text=True); r.append((p.returncode,(p.stderr.split('[')+[''])[1].split(']')[0]))
    return z,*r
if __name__=='__main__':
  T=collections.Counter()
  for f in sys.argv[1:]:
    Z=[json.loads(l).get('source') for l in open(f)]; Z=[z for z in Z if z]
    with Pool(4) as p: R=p.map(go,Z,8)
    L=[x for x in R if x[1][0] and not x[2][0]]; C=collections.Counter('both' if not x[1][0] and not x[2][0] else 'refused' if x[1][0] and x[2][0] else 'WIDER' if x[1][0] else 'lost '+x[2][1] for x in R); T+=C; print(f.split('/')[-1],dict(C),flush=True)
    json.dump(L,open("/tmp/m/wider.json","a"))
  print(T)
