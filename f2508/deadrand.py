# 矛盾した腕の中の計算の乱数。前の版は、事実が矛盾すると証明を捨てていた。捨てなくなると、片腕でだけ本当な事実が漏れた時に隠れなくなる。
# 同じ条件・逆の条件・定数との比較を重ねて実行されない腕を多く作り、値は if・余り・割り算・引き算・field・関数で作る。関数は呼ばない。
# SEC= J= python3 deadrand.py 開始 終了 newlangc [比べる版]   終了=開始+1 で表示
import sys,os,random,time,subprocess,itertools,collections
from concurrent.futures import ThreadPoolExecutor
M=2**64-1
class Bad(Exception): pass
class Ret(Exception): pass
FN='''struct R { a: usize, b: usize }
fn pick(c: bool, x: usize, y: usize) -> usize { if (c) { x } else { y } }
fn small(x: usize, y: usize) -> usize { if (x <= y) { x } else { y } }
fn gap(x: usize, y: usize) -> usize { if (x <= y) { return y - x; } else { unit }; usize(0) }
fn see(x: usize) -> unit { unit }
'''
class G:
    def __init__(g,r): g.r=r; g.k=0; g.old=[]
    def nm(g,p): g.k+=1; return p+str(g.k)
    def v(g,V): r=g.r; return r.choice(V[-3:] if r.random()<.5 else V)
    def cond(g,V):
        r=g.r; t=r.random()
        if g.old and t<.3:
            c,f,vs=r.choice(g.old)
            if all(x in V for x in vs): return c,f
        if t<.42: c=r.choice('cd'); return c,lambda e:e[c]
        x=g.v(V); o=r.choice(['<','<=','<=','<'])
        if r.random()<.45: y=r.randint(0,9); q=(f'{x} {o} usize({y})',(lambda e:e[x]<y) if o=='<' else (lambda e:e[x]<=y),[x])
        else: y=g.v(V); q=(f'{x} {o} {y}',(lambda e:e[x]<e[y]) if o=='<' else (lambda e:e[x]<=e[y]),[x,y])
        g.old.append(q); return q[0],q[1]
    def ex(g,V,d=0):
        r=g.r; t=r.random(); x,y=g.v(V),g.v(V)
        if t<.12: return x,lambda e:e[x]
        if t<.2: k=r.randint(0,9); return f'usize({k})',lambda e:k
        if t<.42:
            def f(e):
                if e[x]<e[y]: raise Bad
                return e[x]-e[y]
            return f'{x} - {y}',f
        if t<.5:
            k=r.randint(1,9)
            def f(e):
                if e[x]<k: raise Bad
                return e[x]-k
            return f'{x} - usize({k})',f
        if t<.57:
            k=r.randint(1,9)
            def f(e):
                if e[x]+k>M: raise Bad
                return e[x]+k
            return f'{x} + usize({k})',f
        if t<.64: k=r.randint(1,9); return f'{x} % usize({k})',lambda e:e[x]%k
        if t<.69: k=r.randint(1,9); return f'{x} / usize({k})',lambda e:e[x]//k
        if t<.75:
            n,h=r.choice([('small',lambda a,b:min(a,b)),('gap',lambda a,b:b-a if a<=b else 0)]); return f'{n}({x}, {y})',lambda e:h(e[x],e[y])
        if t<.79: c=r.choice('cd'); return f'pick({c}, {x}, {y})',lambda e:e[x] if e[c] else e[y]
        if d>2: return x,lambda e:e[x]
        c,f=g.cond(V); a,fa=g.block(V,d+1); b,fb=g.block(V,d+1); return f'if ({c}) {{ {a} }} else {{ {b} }}',lambda e:fa(dict(e)) if f(e) else fb(dict(e))
    def block(g,V,d):
        T=[];F=[];W=list(V)
        for _ in range(g.r.choice([0,0,1,1,2])): a,f=g.let(W,d); T.append(a);F.append(f)
        a,f=g.ex(W,d)
        def h(e):
            for z in F: z(e)
            return f(e)
        return ' '.join(T+[a]),h
    def let(g,V,d):
        r=g.r; t=r.random()
        if t<.6:
            a,f=g.ex(V,d); v=g.nm('v'); V.append(v); return f'let {v} = {a};',lambda e:e.__setitem__(v,f(e))
        if t<.72:
            x,y=g.v(V),g.v(V); p,v,w=g.nm('p'),g.nm('v'),g.nm('v'); s='';W=g.v(V); wr=r.random()<.4
            if wr: s=f' loan_write({p}@a) {{ |z| store(z, {W}) }};'
            V+= [v,w]
            def f(e): e[v]=e[W] if wr else e[x]; e[w]=e[y]
            return f'let {p} = R {{ a: {x}, b: {y} }};{s} let {v} = {p}@a; let {w} = {p}@b;',f
        c,f=g.cond(V)
        if t<.86 and d==0:
            def h(e):
                if not f(e): raise Ret
            return f'if ({c}) {{ unit }} else {{ return unit; }};',h
        a,fa=g.ex(V,d+1); b,fb=g.ex(V,d+1); x,y=g.nm('z'),g.nm('z')
        def h(e): fa(dict(e)) if f(e) else fb(dict(e))
        return f'if ({c}) {{ let {x} = {a}; unit }} else {{ let {y} = {b}; unit }};',h
def gen(seed):
    r=random.Random(seed); g=G(r); V=['n','m','k']; L=[g.let(V,0) for _ in range(r.randint(2,6))]
    src=FN+'fn f(n: usize, m: usize, k: usize, c: bool, d: bool) -> unit {\n '+'\n '.join(t for t,_ in L)+'\n unit\n}\nfn main() -> unit { unit }\n'
    bad=None
    for n,m,k in itertools.product((0,1,2,3,5,7,9,10,M),repeat=3):
        for c in (True,False):
            for d in (True,False):
                e=dict(n=n,m=m,k=k,c=c,d=d)
                try:
                    for _,f in L: f(e)
                except Ret: pass
                except Bad: return src,(n,m,k,c,d)
    return src,bad
def chk(k,s):
    q=subprocess.run([k,'--check','/dev/stdin'],input=s.encode(),capture_output=True,timeout=60); t=(q.stdout+q.stderr).decode(errors='replace')
    return 'OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'P3-INTERNAL' in t or 'Sanitizer' in t else t[t.find('[')+1:t.find(']')]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); ks=sys.argv[3:]; t0=time.time(); lim=float(os.environ.get('SEC','50'))
    if b==a+1: x=gen(a); print(x[0],x[1],[chk(k,x[0]) for k in ks]); sys.exit()
    def one(s):
        if time.time()-t0>lim: return None
        x=gen(s); return s,'bad' if x[1] else 'good',[chk(k,x[0]) for k in ks]
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex: R=[x for x in ex.map(one,range(a,b)) if x]
    print('ran',len(R))
    for i,k in enumerate(ks): print('==',k,collections.Counter((x,v[i]) for s,x,v in R).most_common(6)); print('  FALSEACCEPT',[s for s,x,v in R if x=='bad' and v[i]=='OK'][:10],'CRASH',[s for s,x,v in R if v[i]=='CRASH'][:5])
    if len(ks)>1: print('newly accepted',collections.Counter(x for s,x,v in R if v[0]=='OK' and v[1]!='OK'),'newly refused',[(s,v[0]) for s,x,v in R if v[0]!='OK' and v[1]=='OK'][:6])
