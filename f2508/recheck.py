# 本体を2回以上調べ直すloopの中で、写し・書換え・和・関数を混ぜる乱数。前の回の事実が残ると、危険な形が受理される。
# 先頭の n - j は、1回目の候補（j <= n）が外れて調べ直しになる問い。SEC= J= python3 recheck.py 開始 終了 newlangc…
import os,re,sys,random,itertools,collections,subprocess,time
os.environ['FORM']='span'; sys.path.insert(0,'../f2495/relation-review')
import carry
from carry import G,Out,FN,chk
from concurrent.futures import ThreadPoolExecutor
def st(g):
    while True:
        k=(g.k,list(g.U),list(g.P),list(g.S),g.last); x=g.st()
        if 'loop (' not in x[0]: return x
        g.k,g.U,g.P,g.S,g.last=k
def gen(seed):
    r=random.Random(seed); g=G(r); pre=[st(g) for _ in range(r.randint(1,3))]; P0,U0=list(g.P),list(g.U); S0=list(g.S)
    body=[st(g) for _ in range(r.randint(1,4))]; inside=r.random()<.6
    if not inside: g.U,g.P,g.S=U0,P0,S0; g.last=r.choice(U0); post=[st(g) for _ in range(r.randint(0,2))]
    else: post=[]
    v=g.last if g.last in g.U else r.choice(g.U)
    use=f'if (i < {v}) {{ let e = read(element(s, off + i)); unit }} else {{ unit }};'; ok=lambda e:not e['i']<e[v] or e['off']+e['i']<e['n']
    order=r.random()<.3
    J=lambda L:'\n '.join(t for t,_ in L)
    q='let q0 = n - j0;'
    inner=(use+' '+J(body) if order and v in U0 else J(body)+' '+use) if inside else J(body)
    first=inside and order and v in U0
    fix=lambda t:t.replace('return u8(0);','break u8(0);')
    src=FN+f'''fn f(s: span<read,u8>, off: usize, i: usize, w: usize, c: bool, d: bool) -> u8 {{
 let n = len(s); if (off <= n) {{ unit }} else {{ return u8(0); }}; if (w <= usize(9)) {{ unit }} else {{ return u8(0); }};
 let x0 = n - off;
 {J(pre)}
 let r0 = loop (j0 = usize(0), h0 = off) {{ if (j0 < h0) {{ {q}
 {fix(inner)}
 continue(j0 + usize(1), h0); }} else {{ break u8(1); }} }};
 {J(post)} {'' if inside else use} u8(0)
}}
fn main() -> unit {{ unit }}
'''
    if os.environ.get('DIRECT'): src=re.sub(r'let R \{ m: (\w+), l: (\w+), o: (\w+) \} = (\w+);',r'let \1 = \4@m; let \2 = \4@l; let \3 = \4@o;',src)
    bad=None
    class Hit(Exception): pass
    def u(e):
        if not ok(e): raise Hit
    for n,off,i,w in itertools.product((0,1,3,5,9),(0,1,2,3,5),(0,1,2,7),(0,1,5,9)):
        if off>n: continue
        for c in (0,1):
            for d in (0,1):
                e=dict(off=off,i=i,w=w,c=c,d=d,n=n,x0=n-off)
                try:
                    for _,f in pre: f(e)
                    keep=set(e)
                    try:
                        for _ in range(off):
                            if first: u(e)
                            for _,f in body: f(e)
                            if inside and not first: u(e)
                    except Out: pass
                    for _,f in post: f(e)
                    if not inside: u(e)
                except Out: pass
                except Hit: bad=(n,off,i,w,c,d); break
            if bad: break
        if bad: break
    return src,bad
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); ks=sys.argv[3:]; t0=time.time(); lim=float(os.environ.get('SEC','50'))
    if b==a+1: x=gen(a); print(x[0],x[1],[chk(k,x[0]) for k in ks]); sys.exit()
    def one(s):
        if time.time()-t0>lim: return None
        x=gen(s); return s,'bad' if x[1] else 'good',[chk(k,x[0]) for k in ks]
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex: R=[x for x in ex.map(one,range(a,b)) if x]
    print('ran',len(R))
    for i,k in enumerate(ks):
        print('==',k,collections.Counter((x,v[i]) for s,x,v in R).most_common(12)); print('  FALSEACCEPT',[s for s,x,v in R if x=='bad' and v[i]=='OK'][:10],'CRASH',[s for s,x,v in R if v[i]=='CRASH'][:5])
