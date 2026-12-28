# the names of the functions must not decide the answer
import json,re,subprocess,random,glob
from multiprocessing import Pool
R=random.Random(5); Z=[]
for f in sorted(glob.glob('/tmp/m/sets/*.jsonl')):
    for l in open(f):
        d=json.loads(l)
        s=d.get('source')
        if s and len(set(re.findall(r'^\s*fn (\w+)',s,re.M))-{'main'})>1: Z.append(s)
print(len(Z)); Z=R.sample(Z,min(len(Z),2500))
def turn(s):
    n=sorted(set(re.findall(r'^\s*fn (\w+)',s,re.M))-{'main'})
    for i,x in enumerate(n): s=re.sub(rf'(?<!@)(?<!\.)\b{x}\b(?=\s*[(<])',f'z{len(n)-i:03d}_{x}' if i%2 else f'a{len(n)-i:03d}_{x}',s)
    return s
def run(s):
    q=subprocess.run(['/tmp/m/n34','--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[(.*?)\]',q.stderr); return q.returncode,m and m[1]
def go(s):
    a,b=run(s),run(turn(s)); return a,b,s
with Pool(2) as p: X=p.map(go,Z,16)
D=[x for x in X if x[0]!=x[1]]
import collections; print(len(X),'differ',len(D),collections.Counter((a,b) for a,b,_ in D).most_common(8))
D.sort(key=lambda x:len(x[2]))
for a,b,s in [d for d in D if (d[0][0]==0)!=(d[1][0]==0)][:2]: print(a,b); print(s)
