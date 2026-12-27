import json,subprocess,sys,glob
from multiprocessing import Pool
A,B=sys.argv[1:3]
def run(c,t):
    q=subprocess.run([c,'/dev/stdin'],input=t.encode(),capture_output=True); return q.returncode,q.stdout,q.stderr
def one(z):
    a,b=run(A,z[2]),run(B,z[2]); return z[0],z[1],a[0],b[0],a==b,b[2][:150]
Z=[]
for f in sorted(glob.glob('/tmp/w76/pub/*.jsonl')):
    for i,l in enumerate(open(f)):
        d=json.loads(l)
        if 'source' in d: Z.append((f.split('/')[-1],i,d['source']))
n=ok=0
with Pool(3) as p:
    for r in p.imap_unordered(one,Z,4):
        n+=1; ok+=r[2]==0
        if not r[4]: print(r,flush=True)
print('programs',n,'accepted',ok)
