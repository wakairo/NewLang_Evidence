import subprocess,sys,pathlib,concurrent.futures as cf,re,collections
def chk(c,f):
    try:
        p=subprocess.run([c,"--check",str(f)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
        o=p.stdout.decode(errors='replace'); m=re.search(r'\[([A-Z0-9-]+)\]',o)
        return p.returncode,(m.group(1) if m else o[:60].replace('\n',' '))
    except subprocess.TimeoutExpired: return 124,'TIMEOUT'
fs=sorted(pathlib.Path('/tmp/s/src07').rglob('*.nl'))
def one(f): return f,chk('/tmp/s/b07/newlangc',f),chk('/tmp/s/b/newlangc',f)
with cf.ThreadPoolExecutor(6) as ex: R=list(ex.map(one,fs))
c=collections.Counter((a[0]==0,b[0]==0) for _,a,b in R); print(len(R),c)
for f,a,b in R:
    if a[0]==0 and b[0]!=0: print('A->R',f.relative_to('/tmp/s/src07'),b)
print(collections.Counter(a[1] for f,a,b in R if a[0]!=0 and b[0]==0).most_common(40))
import pickle; pickle.dump(R,open('/tmp/s/R.pkl','wb'))
