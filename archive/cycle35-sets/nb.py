"""nb.py NORMAL HIDDEN ONLY LIST|DIR...: the version that hides the bodies of other functions against the normal one and against the one that only refuses to open them (#2596, cycle 35)."""
import sys,os,re,subprocess,collections,pathlib
from concurrent.futures import ThreadPoolExecutor
V=[os.path.abspath(x) for x in sys.argv[1:4]]; I=[]
for p in sys.argv[4:]: I+=[str(x) for x in sorted(pathlib.Path(p).rglob('*.nl'))] if os.path.isdir(p) else open(p).read().split()
def one(f):
    o=[]
    for v in V: p=subprocess.run([v,'--check',f],capture_output=True,text=True); m=re.search(r'(\d+:\d+)-\S+ error\(\w+\)\[([A-Z0-9-]+)\]: ?(.*)',p.stderr); o.append((p.returncode,m[2] if m else '',m[3][:110] if m else '',m[1] if m else ''))
    return f,o
R=[*ThreadPoolExecutor(4).map(one,I)]; C=collections.Counter
print('programs',len(R),'exits (normal, hidden, only)',C(tuple(x[0] for x in o) for _,o in R))
print('ACCEPTED ONLY WITHOUT BODIES',[f for f,o in R if o[0][0]!=0 and o[1][0]==0][:5]); d=[(f,o[1],o[2]) for f,o in R if o[1]!=o[2]]; print('hidden and only differ',len(d),d[:3])
print('refused without bodies, by words:'); [print(' ',n,*k) for k,n in C((o[1][1],o[1][2]) for _,o in R if o[0][0]==0 and o[1][0]!=0).most_common(40)]
x=[(f,o[0][1],o[1][1]) for f,o in R if o[0][0]==3 and o[1][0]==3 and o[0]!=o[1]]; print('refused by both, other words or place',len(x),C((a,b) for _,a,b in x).most_common(12))
