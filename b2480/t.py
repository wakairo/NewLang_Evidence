import samples as S, random, sys
from concurrent.futures import ThreadPoolExecutor
from mini import *; from run import *
CC='gcc-14'
def ck(src): c=Checker(parse(src)); c.check(); return c
def interp(c, inp, fail, **k):
    r=Run(c.prog, inp, [fail] if fail else [], **k)
    try: r.main(); return 0, r.out, r.stat
    except Trap: return 3, r.out, r.stat
def inputs(rnd):
    o=[[],[0],[1,0],[3,0],[7,5,3,0,0]]
    for _ in range(25):
        o.append([x for _ in range(rnd.randrange(12)) for x in (rnd.randint(1,5), rnd.randint(1,3))]+[0])
    return o
rnd=random.Random(1); jobs=[]
print('accepted samples: interp = native(ASan/UBSan) for every input and every failing allocation')
def job(n,src):
    c=ck(src); cases=[(i,f) for i in inputs(random.Random(1)) for f in range(0,8)]
    exp=[interp(c,i,f) for i,f in cases]
    got=native(c,cases,('-O1','-g','-fsanitize=address,undefined'),CC)
    bad=[(x,e[:2],g) for x,e,g in zip(cases,exp,got) if (e[0],e[1])!=(g[0],g[1])]
    return n,c.stats,len(cases),sum(e[2]['take'] for e in exp),sum(e[2]['refused'] for e in exp),sum(e[0]==3 for e in exp),bad[:1]
def safe(a):
    try: return job(*a)
    except Exception as e: return a[0],type(e).__name__,str(e)[:300]
L=list(S.ok.items())+[('RT '+k,v[0]) for k,v in S.rt.items() if v[1]!='static']
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(safe,L): print('  ',*r)
print('faulty samples')
for k,(src,want) in list(S.bad.items())+[(k,v) for k,v in S.rt.items() if v[1]=='static']:
    print('  ',k, 'want',want,'->',check(src))
print('precision')
for k,(src,why) in S.prec.items(): print('  ',k,'->',check(src),'|',why)
