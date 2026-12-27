import subprocess,glob,random,json
from concurrent.futures import ThreadPoolExecutor
F=sorted(set(glob.glob('/tmp/p18/m/tests/**/*.nl',recursive=True))); random.seed(18); F=random.sample(F,500)+['/home/user/w/p2567/scale/web.nl','/tmp/p18/deep5.nl']
P=[json.loads(l) for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')) for l in random.sample(open(f).readlines(),20)]
F=[('f',f) for f in F]+[('s',d['source']) for d in P if 'source' in d]
def one(x):
    a=subprocess.run(['./mas/newlangc',x[1] if x[0]=='f' else '/dev/stdin'],input=None if x[0]=='f' else x[1],capture_output=True,text=True)
    return 'Sanitizer' in a.stderr,x[1][:80],a.stderr[:600] if 'Sanitizer' in a.stderr else ''
with ThreadPoolExecutor(2) as p: R=list(p.map(one,F))
print(len(R),[r for r in R if r[0]][:3])
