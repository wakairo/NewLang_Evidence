import subprocess,sys,glob,json
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; F=sorted(glob.glob('/tmp/p20/m/**/*.nl',recursive=True))
def one(f):
    r=[subprocess.run([x,'--audit-summaries',f],capture_output=True,text=True) for x in(A,B)]
    return f,r
def norm(t):
    return [json.loads(l) for l in t.splitlines()]
def drop(x):
    return {k:drop(v) for k,v in x.items() if k!='absent_variants'} if isinstance(x,dict) else [drop(v) for v in x] if isinstance(x,list) else x
n=w=d=0
with ThreadPoolExecutor(4) as p:
    for f,(a,b) in p.map(one,F):
        n+=1; w+=b.returncode==5
        if a.returncode!=b.returncode or drop(norm(a.stdout))!=drop(norm(b.stdout)) or a.stderr!=b.stderr: d+=1; print(f)
print('audit',n,'wrong',w,'diff',d)
