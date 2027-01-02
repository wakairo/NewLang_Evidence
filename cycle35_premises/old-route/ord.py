import subprocess,sys,collections as C,concurrent.futures as F
def r(b,o,f): q=subprocess.run([b,*o,f],capture_output=True); return q.returncode,q.stderr.decode(errors='replace').split('\n')[0]
def one(f): return f,[(r('/tmp/s3m',o,f),r('/tmp/ordonly',o,f)) for o in ([],['--emit-c-library'])]
for L in sys.argv[1:]:
    c=[C.Counter(),C.Counter()]; bad=set(); n=0
    with F.ThreadPoolExecutor(4) as p:
        for f,x in p.map(one,open(L).read().split()):
            n+=1
            for k,(a,b) in enumerate(x):
                c[k][(a[0],b[0])]+=1
                if a[0]==0 and b[0]: bad.add((f,k,b[1][-150:]))
    print(L,n,[dict(y) for y in c]); print(len({b[0] for b in bad}))
    for b in sorted(bad)[:40]: print(b)
