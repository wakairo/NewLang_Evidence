"""The same model, aimed at one call f(w, w) whose two formals are the same owner."""
import sys, random, collections; sys.path.insert(0,__file__.rsplit('/',1)[0]); import model as P
for stage in (3,1):
    P.STAGE=stage
    for off in (set(),{"formals-may-alias"}):
        h=collections.Counter()
        for seed in range(6000):
            r=random.Random(seed); w=("w","p",9)
            f,g=("f",9,0),("f",9,1); st=P.S((),(),P.learned("knowlen",f,0)|P.learned("knowlen",g,0),())
            body=[("knowlen",f,0,[("knowlen",g,0,P.gen(r,2,[f,g],[],st,off))])]
            prog=[("loan","p",[("append",w,1,[]),("call",(w,w),body)])]
            P.check(prog,P.S("pq",(),(),()),off)
            m=P.M(r,off); m.own={"p":m.alloc(r.randint(0,5)),"q":m.alloc(0)}
            try: P.run(prog,m,{},{}); h["ok"]+=1
            except P.Hole as e: h[str(e)]+=1
        print(stage,off,dict(h))
