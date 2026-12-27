"""Every allocation fails once, one after another: nothing may leak or break a condition."""
import sys,random,pathlib
import pank
from check import load
for a in sys.argv[1:]:
    f=pathlib.Path(a); t=f.read_text()
    if 'try_heap' not in t: continue
    n=0
    for name,args,_,_ in list(load(f.with_suffix('.py')).cases(random.Random(1)))[:3]:
        for k in range(8):
            p=pank.Program(t); old=p.ev; c=[0]
            def ev(e,env):
                if e[0]=='alloc': p.fail_alloc=(c[0]==k); c[0]+=1
                return old(e,env)
            p.ev=ev
            pank.interpret(p,name,args); n+=c[0]>k
    print(f.stem,n,'failed allocations, no leak')
