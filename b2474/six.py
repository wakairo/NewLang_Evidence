import sys,os
os.environ['DOM']='1'; os.environ['READ']='1'
sys.argv=['x','proto','','']
import cause as C, fuzz56 as F
from cause import walk,edit,chk
for s in (70541,72662,73125,73242,73675,73785):
    prog,dom=F.make(s); w=chk(F.emit(prog,dom,{}))
    go=True
    while go:
        go=False
        for p,x in list(walk(prog)):
            if x[0]=='free' and x[1]>=3: continue
            alts=[lambda s:[]]+([lambda s:list(s[2]),lambda s:list(s[3])] if x[0]=='if' else [])
            for a in alts:
                try: q=edit(prog,p,a); r=chk(F.emit(q,dom,{})); ok=r[1]==w[1] and not F.oracle(q,dom)
                except Exception: ok=False
                if ok: prog=q; go=True; break
            if go: break
    print(s,w,dom,prog); open(f'small/all-{s}.nl','w').write(F.emit(prog,dom,{}))
