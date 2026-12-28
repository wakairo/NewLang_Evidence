# aud.py EXE N SEED : --audit-summaries against --check, on public programs and tests/p2590
import json,random,subprocess,sys,glob,collections
from multiprocessing import Pool
exe,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def go(s):
    a=subprocess.run([exe,'--check','/dev/stdin'],input=s,capture_output=True,text=True)
    b=subprocess.run([exe,'--audit-summaries','/dev/stdin'],input=s,capture_output=True,text=True)
    last=json.loads(b.stdout.strip().split('\n')[-1]) if b.stdout.strip() else {}
    return a.returncode,b.returncode,a.stderr==b.stderr,last,s
if __name__=='__main__':
    Z=[json.loads(l).get('source') for f in sorted(glob.glob('/tmp/m/sets/*.jsonl')) for l in open(f)]
    Z=random.Random(seed).sample([z for z in Z if z],n)+[open(f).read() for g in('/tmp/m/up/tests/p2590/*/*.nl','/tmp/m/mixs/*.nl','/tmp/m/r18/good/S*.pank','/tmp/m/r19/pos/S*.pank') for f in glob.glob(g)]
    with Pool(4) as p: X=p.map(go,Z,4)
    C=collections.Counter((x[0],x[1]) for x in X); print(len(X),dict(C),'other message',sum(not x[2] for x in X))
    T=collections.Counter()
    for x in X:
        for k,v in x[3].items():
            if isinstance(v,int): T[k]+=v
    print(dict(T))
    for x in [x for x in X if x[0]!=x[1] or not x[2]][:2]: print(x[4])
