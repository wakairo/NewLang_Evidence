"""Do two compilers give the same verdict, diagnostics and C? csame.py OLD NEW SET.jsonl..."""
import json,subprocess,sys
from multiprocessing import Pool
OLD,NEW,*S=sys.argv[1:]
def f(z):
    n,t=z; o=[]
    for b in (OLD,NEW):
        try:
            r=subprocess.run([b,'/dev/stdin'],input=t,capture_output=True,text=True,timeout=120); o.append((r.returncode,r.stdout,r.stderr))
        except subprocess.TimeoutExpired: o.append('timeout')
    return n,o[0]==o[1],o[0][0],o[1][0],(o[0][2][:160],o[1][2][:160])
if __name__=='__main__':
    Z=[(f'{f}:{i}',json.loads(l).get('source')) for f in S for i,l in enumerate(open(f))]
    Z=[z for z in Z if z[1]]; d=0; ok=0
    with Pool(4) as p:
        for r in p.imap_unordered(f,Z,8):
            ok+=r[2]==0
            if not r[1]: d+=1; print(*r)
    print(len(Z),'programs',ok,'became C',d,'differ')
