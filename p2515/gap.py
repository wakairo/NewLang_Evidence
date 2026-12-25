import json,sys,subprocess,re,tempfile,os
from concurrent.futures import ThreadPoolExecutor
C=sys.argv[1]
def run(t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t);f.flush();r=subprocess.run([C,'--check',f.name],capture_output=True,text=True)
        return r.returncode,(re.findall(r'\[([A-Z0-9-]+)\]',r.stderr) or [''])[0]
def one(z):
    t=z['source']
    i=t.rindex('fn main'); return z['id'],run(t),run(t[:i]+'fn main() -> unit { unit }\n')
Z=[json.loads(l) for f in sys.argv[2:] for l in open(f)]
Z=[z for z in Z if z['expected']=='safe']
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,Z))
from collections import Counter
print(len(R),Counter((a[0]==0,b[0]==0) for _,a,b in R))
print([(i,a) for i,a,b in R if a[0] and not b[0]][:8])
