# loop の引数の関係の乱数。関数は呼ばない（呼ぶと呼出しごとの検査が先に断る）。危険＝どれかの入力で、引き算が負、足し算があふれる、範囲外を読む。
# SEC= J= C17=1 python3 looprand.py 開始 終了 newlangc…   終了=開始+1 で表示。loop を腕・match・二重の腕・関数の中に置き、後の条件と問いを混ぜる。
import sys,os,random,time,subprocess,itertools,collections
from concurrent.futures import ThreadPoolExecutor
MAX=2**64-1
class Bad(Exception): pass
class Ret(Exception): pass
class Stop(Exception): pass
def sub(a,b):
    if a<b: raise Bad
    return a-b
def add(a,b):
    if a+b>MAX: raise Bad
    return a+b
class G:
    def __init__(g,r): g.r=r; g.k=0; g.P=[]
    def nm(g,p): g.k+=1; return p+str(g.k)
    def val(g,V): x=g.r.choice(V[-4:] if g.r.random()<.6 else V); return x,lambda e:e[x]
    def cmp(g,V,W=None):
        x,_=g.val(V); y=g.r.choice(W or V); o=g.r.choice(['<','<=','<=','<','==']) ; f={'<':lambda a,b:a<b,'<=':lambda a,b:a<=b,'==':lambda a,b:a==b}[o]
        if g.r.random()<.2: return f'usize(0) < {x}',lambda e:e[x]>0
        return f'{x} {o} {y}',lambda e:f(e[x],e[y])
    def loop(g,V,I):   # expression of type usize
        r=g.r; n=r.randint(1,3); ps=[g.nm('i') for _ in range(n)]; ini=[]
        for p in ps:
            t=r.random()
            if t<.75: x,f=g.val(V); ini.append((x,f))
            else: ini.append(('usize(0)',lambda e:0))
        # an edge gives each parameter a new value
        def edge(U,down,up):
            a=[]
            for p in ps:
                t=r.random()
                if p in down and t<.7: a.append((f'{p} - usize(1)',lambda e,p=p:sub(e[p],1)))
                elif p in up and t<.7: a.append((f'{p} + usize(1)',lambda e,p=p:add(e[p],1)))
                elif t<.75: a.append((p,lambda e,p=p:e[p]))
                elif t<.9: q=r.choice(ps); a.append((q,lambda e,q=q:e[q]))
                else: q=r.choice(U); a.append((q,lambda e,q=q:e[q]))
            return 'continue('+', '.join(x for x,_ in a)+');',a
        U=V+ps
        def brk():
            x=r.choice(ps) if r.random()<.8 else r.choice(U); return f'break {x};',x
        def tree(d,down,up,body):
            t=r.random()
            if d==0 or (d<3 and t<.55):
                w=r.random(); p=r.choice(ps)
                if w<.35: c,f=f'usize(0) < {p}',lambda e:e[p]>0; D,Q=down|{p},up
                elif w<.75: y=r.choice(U); c,f=f'{p} < {y}',lambda e:e[p]<e[y]; D,Q=down,up|{p}
                elif w<.88: c=r.choice('cd'); f=lambda e,c=c:e[c]; D,Q=down,up
                else: c,f=g.cmp(U); D,Q=down,up
                a,fa=tree(d+1,D,Q,body); b,fb=tree(d+1,down,up,body) if r.random()<.35 else (lambda z:(z[0],lambda e:('b',e[z[1]])))(brk())
                pre='';fp=None
                if r.random()<.25:
                    q=g.query(U,V); pre,fp=q
                def h(e):
                    if f(e):
                        if fp: fp(e)
                        return fa(e)
                    return fb(e)
                return f'if ({c}) {{ {pre} {a} }} else {{ {b} }}',h
            if t<.85:
                s,a=edge(U,down,up); return s,lambda e:('c',[f(e) for _,f in a])
            s,x=brk(); return s,lambda e:('b',e[x])
        b,fb=tree(0,frozenset(),frozenset(),None)
        def run(e):
            e=dict(e); v=[f(e) for _,f in ini]
            for _ in range(60):
                e.update(zip(ps,v)); k,v2=fb(e)
                if k=='b': return v2
                if v2==v: raise Stop
                v=v2
            raise Stop
        return 'loop ('+', '.join(f'{p} = {x}' for p,(x,_) in zip(ps,ini))+f') {{ {b} }}',run
    def query(g,U,V):
        x,y=g.r.choice(U),g.r.choice(U); q=g.nm('q'); t=g.r.random()
        if t<.8 or True:
            if x==y: y=g.r.choice(V)
            return f'let {q} = {x} - {y};',lambda e:sub(e[x],e[y])
    def place(g,V,d=0):  # a loop, somewhere inside
        r=g.r; t=r.random()
        if d>1 or t<.35: return g.loop(V,None)
        if t<.7:
            c,f=(lambda z:(z,lambda e:e[z]))(r.choice('cd')) if r.random()<.6 else g.cmp(V); a,fa=g.place(V,d+1); b,fb=('usize(0)',lambda e:0) if r.random()<.6 else g.place(V,d+1)
            return f'if ({c}) {{ {a} }} else {{ {b} }}',lambda e:fa(e) if f(e) else fb(e)
        if t<.8: a,fa=g.place(V,d+1); k=g.nm('k'); return f'{{ let {k} = {a}; {k} }}',fa
        if t<.9:
            x,f=g.val(V); k=g.nm('k'); a,fa=g.place(V+[k],d+1); return f'match opt(c, {x}) {{ None => {{ usize(0) }}, Some({k}) => {{ {a} }}, }}',lambda e:fa({**e,k:f(e)}) if e['c'] else 0
        a,fa=g.place(V,d+1); k,j=g.nm('w'),g.nm('w'); x,f=g.val(V)
        return f'{{ let {k} = R {{ a: {a}, b: {x} }}; {k}@a }}',fa
    def stmts(g,V,n):
        r=g.r; T=[];F=[]
        for _ in range(n):
            t=r.random()
            if t<.35 or len(V)<4:
                a,f=g.place(V); v=g.nm('v'); T.append(f'let {v} = {a};'); F.append(lambda e,v=v,f=f:e.__setitem__(v,f(e))); V.append(v)
            elif t<.55:
                q,f=g.query(V,V); T.append(q); F.append(f)
            elif t<.8:
                c,f=g.cmp(V,['n','m','k']); q,h=g.query(V,V); y=r.random()<.3; q2,h2=g.query(V,V)
                T.append(f'if ({c}) {{ {q} unit }} else {{ {q2+" " if y else ""}unit }};'); F.append(lambda e,f=f,h=h,h2=h2,y=y:h(e) if f(e) else h2(e) if y else None)
            else:
                c,f=g.cmp(V,['n','m','k'])
                def rr(e,f=f):
                    if not f(e): raise Ret
                T.append(f'if ({c}) {{ unit }} else {{ return unit; }};'); F.append(rr)
        return T,F
def gen(seed):
    r=random.Random(seed); g=G(r); V=['n','m','k']; T,F=[],[]
    if r.random()<.5:
        c,f=g.cmp(V)
        def rr(e,f=f):
            if not f(e): raise Ret
        T.append(f'if ({c}) {{ unit }} else {{ return unit; }};'); F.append(rr)
    a,b=g.stmts(V,r.randint(2,5)); T+=a;F+=b
    src='struct R { a: usize, b: usize }\nfn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }\nfn f(n: usize, m: usize, k: usize, c: bool, d: bool) -> unit {\n '+'\n '.join(T)+'\n unit\n}\nfn main() -> unit { unit }\n'
    bad=None
    for n,m,k in itertools.product((0,1,2,5,MAX),repeat=3):
        for c in (False,True):
            for d in (False,True):
                e=dict(n=n,m=m,k=k,c=c,d=d)
                try:
                    for f in F: f(e)
                except (Ret,Stop): pass
                except Bad: bad=(n,m,k,c,d); break
            if bad: break
        if bad: break
    return src,bad
def chk(k,s):
    q=subprocess.run([k]+(['--emit-c17-to','/dev/null'] if False else ['--check'])+['/dev/stdin'],input=s.encode(),capture_output=True,timeout=60); t=(q.stdout+q.stderr).decode(errors='replace')
    return 'OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'internal' in t or 'Sanitizer' in t else t[t.find('[')+1:t.find(']')]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); ks=sys.argv[3:]; t0=time.time(); lim=float(os.environ.get('SEC','50'))
    if b==a+1: x=gen(a); print(x[0],x[1],[chk(k,x[0]) for k in ks]); sys.exit()
    def one(s):
        if time.time()-t0>lim: return None
        x=gen(s); return s,'bad' if x[1] else 'good',[chk(k,x[0]) for k in ks],len(x[0])
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex: R=[x for x in ex.map(one,range(a,b)) if x]
    print('ran',len(R))
    for i,k in enumerate(ks):
        c=collections.Counter((x[1],x[2][i]) for x in R); fa=sorted((l,s) for s,x,v,l in R if x=='bad' and v[i]=='OK')
        print('==',k,c.most_common(8)); print('  FALSEACCEPT',len(fa),[s for _,s in fa[:10]],'CRASH',[s for s,x,v,l in R if v[i]=='CRASH'][:5])
