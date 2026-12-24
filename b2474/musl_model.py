"""Weak (one world, may-sets, weak update through several targets) against split worlds, on the mainline shapes."""
import itertools
N=None
class Bad(Exception): pass
# ---- weak: mem[node][field] = set of targets. A MATCH on a field runs each possible arm and joins.
class W:
    def __init__(s,nodes): s.m={n:{'next':{N},'prev':{N}} for n in nodes}
    def copy(s): w=W([]); w.m={n:{f:set(v) for f,v in d.items()} for n,d in s.m.items()}; return w
    def join(s,o): 
        for n in s.m:
            for f in s.m[n]: s.m[n][f]|=o.m[n][f]
        return s
def live(w,ts):
    for t in ts:
        if t not in w.m: raise Bad(f'stale {t}')
def wr(w,ts,f,v):
    live(w,ts)
    for t in ts: w.m[t][f]= set(v) if len(ts)==1 else w.m[t][f]|set(v)
def match(w,v,none,some):
    outs=[]
    if N in v: x=w.copy(); none(x); outs.append(x)
    s={t for t in v if t is not N}
    if s: x=w.copy(); some(x,s); outs.append(x)
    r=outs[0]
    for o in outs[1:]: r.join(o)
    w.m=r.m
def insque(w,e,pred):
    def some(x,p):
        live(x,p); wr(x,e,'next',set().union(*[x.m[q]['next'] for q in p])); wr(x,e,'prev',p); wr(x,p,'next',e)
        nx=set().union(*[x.m[q]['next'] for q in e]); match(x,nx,lambda y:0,lambda y,n:wr(y,n,'prev',e))
    match(w,pred,lambda x:(wr(x,e,'prev',{N}),wr(x,e,'next',{N})),some)
def remque(w,e):
    nx=set(w.m[e]['next']); pv=set(w.m[e]['prev'])
    match(w,nx,lambda x:0,lambda x,n:wr(x,n,'prev',pv)); match(w,pv,lambda x:0,lambda x,p:wr(x,p,'next',nx))
def rd(w,n,f): live(w,{t for t in w.m[n][f] if t is not N})
def tail(w,do_rem=True):
    for n,f in(('a','next'),('b','next'),('c','prev'),('b','prev')): rd(w,n,f)
    if do_rem: remque(w,'b')
    del w.m['b']; rd(w,'a','next'); rd(w,'c','prev')
def start():
    w=W('abc'); insque(w,{'a'},{N}); insque(w,{'c'},{'a'}); return w
def condins(arms,mode,rem=True):
    ws=[]
    for p in arms:
        w=start()
        if p!='skip': insque(w,{'b'},p)
        ws.append(w)
    if mode=='weak':
        r=ws[0]
        for o in ws[1:]: r.join(o)
        ws=[r]
    for w in ws: tail(w,rem)
def selpos(mode,rem=True):
    ps=[{'a'},{'c'}] if mode=='split' else [{'a','c'}]
    for p in ps: w=start(); insque(w,{'b'},p); tail(w,rem)
def condstore(mode):
    ws=[]
    for wr_ in(1,0):
        w=W(['p','q'])
        if wr_: wr(w,{'p'},'next',{'q'})
        ws.append(w)
    if mode=='weak': ws=[ws[0].join(ws[1])]
    for w in ws: rd(w,'p','next'); wr(w,{'p'},'next',{N}); del w.m['q']; rd(w,'p','next')
def t(f,*a):
    try: f(*a); return 'accept'
    except Bad as e: return f'reject ({e})'
for mode in('split','weak'):
    print(mode,'| selpos',t(selpos,mode),'| condins',t(condins,[{'a'},'skip'],mode),'| headornot',t(condins,[{'a'},{N}],mode),'| BAD selpos no remque',t(selpos,mode,False),'| cond_store',t(condstore,mode),'| BAD condins no remque',t(condins,[{'a'},'skip'],mode,False))
