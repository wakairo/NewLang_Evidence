import subprocess,sys,re,collections,time
from concurrent.futures import ThreadPoolExecutor
def one(f):
    t=time.time(); r=subprocess.run(['./ib/newlangc','--check',f],capture_output=True,text=True); T=time.time()-t
    S=collections.defaultdict(lambda:[0,0,0.0]); bad=collections.Counter()
    for l in r.stderr.splitlines():
        m=re.match(r'D (\S+) (\w+) (\w+)( paths)? ok=(\d) (\S*) ?walks=(\d+) answered=(\d+) ([\d.]+)s',l)
        if not m: continue
        k=(m[2]+' '+m[3]+(m[4] or '')+(' ok' if m[5]=='1' else ' refused')); s=S[k]; s[0]+=1; s[1]+=int(m[7]); s[2]+=float(m[9])
        if m[5]=='0': bad[m[1],m[6]]+=1
    return f,r.returncode,T,S,bad
with ThreadPoolExecutor(2) as p:
    for f,rc,T,S,bad in p.map(one,sys.argv[1:]):
        print(f"== {f} rc={rc} total {T:.1f}s, outside definitions {T-sum(s[2] for s in S.values()):.1f}s")
        for k,s in sorted(S.items(),key=lambda x:-x[1][2]):
            if s[2]>.05: print(f"   {k:34} n={s[0]:3} walks={s[1]:6} {s[2]:6.2f}s")
        print('   refused:',dict(bad))
