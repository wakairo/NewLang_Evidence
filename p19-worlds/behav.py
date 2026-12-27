"""usage: behav.py OLD NEW COUNT SEED : runs both C of public programs whose C differs; exit status, output, sanitizer"""
import json,glob,subprocess,sys,random,tempfile,collections,os
from concurrent.futures import ThreadPoolExecutor
A,B,N,S=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
L=[json.loads(l)['source'] for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')) for l in open(f) if '"source"' in l]
random.seed(S); L=random.sample(L,N)
def one(s):
    a,b=[subprocess.run([x,'/dev/stdin'],input=s,capture_output=True,text=True) for x in(A,B)]
    if a.returncode or b.returncode or a.stdout==b.stdout: return 'skip',s
    out=[]
    with tempfile.TemporaryDirectory() as d:
        for i,x in enumerate((a,b)):
            open(f'{d}/{i}.c','w').write(x.stdout)
            c=subprocess.run(['gcc','-std=c17','-O1','-Wall','-Wextra','-Werror','-fsanitize=address,undefined',f'{d}/{i}.c','-o',f'{d}/{i}'],capture_output=True,text=True)
            if c.returncode: out.append(('cc',c.stderr[:300])); continue
            r=subprocess.run([f'{d}/{i}'],capture_output=True,text=True); out.append((r.returncode,r.stdout,'runtime error' in r.stderr or 'AddressSanitizer' in r.stderr,r.stderr[:80]))
    return ('same' if out[0]==out[1] else 'DIFF'),s,out
with ThreadPoolExecutor(4) as p: R=list(p.map(one,L))
print(collections.Counter(r[0] for r in R)); print(collections.Counter(str(r[2][0][0]) for r in R if r[0]=='same'))
for r in R:
    if r[0]=='DIFF': print(r[2]); print(r[1][:1500]); break
