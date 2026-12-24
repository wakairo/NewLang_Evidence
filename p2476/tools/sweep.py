# usage: sweep.py TREE BINA BINB : compare exit+hash of check/emit over corpus.tsv + all tracked .nl
import sys,subprocess,hashlib,re,concurrent.futures as cf
tree,*bins=sys.argv[1:]
fs=subprocess.run(['git','-C',tree,'ls-files','*.nl'],capture_output=True,text=True).stdout.split()
def r(b,f):
    p=subprocess.run([b,f],cwd=tree,capture_output=True); q=subprocess.run([b,'--check',f],cwd=tree,capture_output=True)
    d=re.search(rb'\[([A-Z0-9-]+)\]',p.stderr); return q.returncode,p.returncode,(d.group(1).decode() if d else '-'),hashlib.sha256(p.stdout).hexdigest()[:10]
with cf.ThreadPoolExecutor(4) as ex: res=list(ex.map(lambda f:[r(b,f) for b in bins],fs))
from collections import Counter
c=Counter()
for f,(a,b) in zip(fs,res):
    if a==b: c['same',a[1]]+=1;continue
    k='check' if a[0]!=b[0] else 'lost' if a[1]==0!=b[1] else 'gain' if b[1]==0!=a[1] else 'text' if a[1]==0 else 'diag'
    c[k]+=1
    print(k,f,a,b)
print(len(fs),dict(c))
