"""Kept fuzz programs: compiled C under ASan must print what the executor prints."""
import json, random
from concurrent.futures import ThreadPoolExecutor
from mini import *; from run import *
def one(t):
    pr=eval(t); c=Checker(pr); c.check(); r=random.Random(t); cs=[]; ex=[]
    for _ in range(30):
        inp=[r.randint(0,3) for _ in range(40)]; f=r.choice([0,0,r.randint(1,6)]); R=Run(pr,inp,[f],limit=3000)
        try: R.main(); ex.append((0,R.out)); cs.append((inp,f))
        except Trap: ex.append((3,R.out)); cs.append((inp,f))
        except Limit: pass
    got=native(c,cs,('-O0','-w','-fsanitize=address,undefined'),'gcc-14')
    return len(cs),sum(a!=b[:2] for a,b in zip(ex,got))
import sys; P=json.load(open('fuzz_keep.json'))[int(sys.argv[1])::int(sys.argv[2])]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,P))
print(len(P),'programs',sum(a for a,_ in R),'runs; differences:',sum(b for _,b in R))
