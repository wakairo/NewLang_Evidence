"""cost.py COMPILER...: least of 3, one at a time, over every third form and every sixth damaged one."""
import subprocess,sys,time
from forms import *
S=[program(*c) for c in list(cells())[::9]]; B=[]
for c in cells():
    if c[0] in OWN or c[1]=="own":
        s=program(*c); i=s.find("release_heap(h); ",len(DECL)); B.append(s[:i]+s[i+17:])
S+=B[::4]
for cc in sys.argv[1:]:
    R={"accepted":[],"refused":[]}
    for s in S:
        open("k.nl","w").write(s); b=9
        for _ in range(3): t=time.perf_counter(); q=subprocess.run([cc,"--check","k.nl"],capture_output=True); b=min(b,time.perf_counter()-t)
        R["refused" if q.returncode else "accepted"].append(b*1e3)
    for k,v in R.items():
        v.sort(); print(cc.split("/")[-2],k,len(v),*("%.1f"%v[min(len(v)-1,int(len(v)*p))] for p in (.5,.95,.99)),"%.1f"%v[-1],flush=True)
