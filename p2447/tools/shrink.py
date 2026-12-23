import sys; sys.argv=['x','./n1','0','0','af']+sys.argv[1:]
import random,subprocess,arrfuzz as A
seed,mode,pat=int(sys.argv[5]),sys.argv[6],sys.argv[7]
r=random.Random(seed); b=A.blk(r,2); init=[[r.choice([1,2,2,5,0]) for _ in range(3)] for _ in 'pq']; fl=r.random()<.5
def bad(b):
    src=A.prog(b,mode,init,[],[],fl); open('sh.nl','w').write(src)
    k=subprocess.run(['./n1','--check','sh.nl'],capture_output=True,text=True); return pat in k.stderr
def cands(b):
    for i,s in enumerate(b):
        yield b[:i]+b[i+1:]
        if s[0]=='if':
            yield b[:i]+s[2]+b[i+1:]; yield b[:i]+s[3]+b[i+1:]
            for c in cands(s[2]): yield b[:i]+[('if',s[1],c,s[3])]+b[i+1:]
            for c in cands(s[3]): yield b[:i]+[('if',s[1],s[2],c)]+b[i+1:]
assert bad(b)
go=True
while go:
    go=False
    for c in cands(b):
        if bad(c): b=c; go=True; break
bad(b); print(b); print(open('sh.nl').read().split('\n')[0]); print(subprocess.run(['./n1','--check','sh.nl'],capture_output=True,text=True).stderr)
