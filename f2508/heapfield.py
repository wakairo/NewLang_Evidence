# 1本目と2本目の境目の乱数：HeapArray を持つ struct の t@used を直接読み、書換え・組み直し・取り替え・矛盾した腕を混ぜ、長さとの関係を正しく追うかを見る。
# SEC= J= NAT=1 python3 heapfield.py 開始 終了 newlangc…   終了=開始+1 で表示。NAT=1 は受理した正しい例をASan/UBSanで実行
import sys,os,random,itertools,collections,subprocess,time,tempfile
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
class Skip(Exception): pass
TOP='''struct T { d: HeapArray<u8>, u: usize }
fn see(x: u8) -> unit { unit }
fn end(t: T) -> unit { let T { d, u } = t; release_heap(d); unit }
fn setu(t: ref<write,T>, k: usize) -> unit { store(t@u, k); unit }
fn mk(d: HeapArray<u8>, k: usize) -> T { T { d: d, u: k } }
fn cut(t: T, k: usize) -> T { let T { d, u } = t; if (k <= u) { T { d: d, u: k } } else { T { d: d, u: u } } }
fn cap(t: ref<read,T>) -> usize { len(array_span(t@d)) }
fn room(x: usize, y: usize) -> usize { if (x <= y) { return y - x; } else { unit }; usize(0) }
'''
class G:
    def __init__(g,r): g.r=r; g.k=0; g.old=[]; g.len=['n','n','m']
    def nm(g,p): g.k+=1; return p+str(g.k)
    def num(g,V): return g.r.choice(V[-3:] if g.r.random()<.5 else V)
    def ln(g,V): return g.r.choice([x for x in g.len if x in V]) if g.r.random()<.65 else g.num(V)   # 長さらしい数を多く使う
    def cond(g,V):
        r=g.r
        if g.old and r.random()<.3:
            c=r.choice(g.old)
            if all(x in V for x in c[2]): return c
        if r.random()<.35: c=r.choice('cd'); return c,lambda e:e[c],[c]
        x,y=g.num(V),g.num(V); o=r.choice(['<','<=']); q=(f'{x} {o} {y}',(lambda e:e[x]<e[y]) if o=='<' else (lambda e:e[x]<=e[y]),[x,y]); g.old.append(q); return q
    def step(g,V,O,d=0):   # O: names of T owners
        r=g.r; t=r.random(); a=r.choice(O)
        if t<.22: v=g.nm('v'); V.append(v); g.len.append(v); return f'let {v} = {a}@u;',lambda e:e.__setitem__(v,e[a][1])
        if t<.30: v=g.nm('v'); V.append(v); g.len.append(v); return f'let {v} = loan_read({a}) {{ |r| cap(r) }};',lambda e:e.__setitem__(v,e[a][0])
        if t<.36: v=g.nm('v'); V.append(v); g.len.append(v); return f'let {v} = loan_read({a}@d) {{ |r| len(array_span(r)) }};',lambda e:e.__setitem__(v,e[a][0])
        if t<.46: x=g.ln(V); return f'loan_write({a}@u) {{ |z| store(z, {x}) }};',lambda e:e[a].__setitem__(1,e[x])
        if t<.52: x=g.ln(V); return f'loan_write({a}) {{ |z| setu(z, {x}) }};',lambda e:e[a].__setitem__(1,e[x])
        if t<.60:
            v=g.nm('v'); x,y=g.num(V),g.num(V); V.append(v); return f'let {v} = room({x}, {y});',lambda e:e.__setitem__(v,max(0,e[y]-e[x]))
        if t<.74 and d==0:
            n=g.nm('t'); k=r.randrange(4); O.remove(a)
            if k==0: x=g.ln(V); O.append(n); return f'let {n} = cut({a}, {x});',lambda e:e.__setitem__(n,[e[a][0],min(e[x],e[a][1])])
            if k==1: x=g.ln(V); p,q=g.nm('d'),g.nm('u'); O.append(n); V.append(q); return f'let T {{ d: {p}, u: {q} }} = {a}; let {n} = T {{ d: {p}, u: {x} }};',lambda e:(e.__setitem__(q,e[a][1]),e.__setitem__(n,[e[a][0],e[x]])) and None
            if k==2 and O:
                b=O.pop(); m=g.nm('t'); c=r.choice('cd'); W=g.nm('w'); O+= [n,m]
                def f(e): e[n],e[m]=(e[a],e[b]) if e[c] else (e[b],e[a])
                g.pair=True; return f'let P {{ x: {n}, y: {m} }} = if ({c}) {{ P {{ x: {a}, y: {b} }} }} else {{ P {{ x: {b}, y: {a} }} }};',f
            O.append(n); return f'let {n} = {a};',lambda e:e.__setitem__(n,e[a])
        if t<.88 or d>1:
            c,f,_=g.cond(V); W=list(V); A=[g.step(W,O,d+1) if d<2 else g.use(V,O) for _ in range(r.randint(1,2))]; W=list(V); B=[g.step(W,O,d+1) if d<2 else g.use(V,O)] if r.random()<.5 else []
            def h(e):
                z={k:v for k,v in e.items()}   # owners are shared lists, numbers are local
                for _,k in (A if f(e) else B): k(z)
            return f'if ({c}) {{ {" ".join(s for s,_ in A)} unit }} else {{ {" ".join(s for s,_ in B)} unit }};',h
        return g.use(V,O)
    def use(g,V,O):
        r=g.r; a=r.choice(O); i=g.num(V); t=r.random(); y=g.ln(V); v=g.nm('g')
        def rd(e):
            if e[i]>=e[a][0]: raise Bad
        R=f'loan_read({a}@d) {{ |r| let s = array_span(r); see(read(element(s, {i}))) }};'
        if t<.35: return f'let {v} = {a}@u; if ({i} < {v}) {{ {R} unit }} else {{ unit }};',lambda e:rd(e) if e[i]<e[a][1] else None
        if t<.6: return f'if ({i} < {y}) {{ {R} unit }} else {{ unit }};',lambda e:rd(e) if e[i]<e[y] else None
        if t<.63: return R,rd
        def sb(e):
            if e[y]>e[a][0]: raise Bad
        return f'loan_read({a}@d) {{ |r| let s = array_span(r); let q = subspan(s, usize(0), {y}); unit }};',sb
def gen(seed):
    r=random.Random(seed); g=G(r); V=['i','k','n','m']; O=['a','b']; ini=[r.choice([z,z,z,'k','usize(0)']) for z in 'nm']
    L=[g.step(V,O) for _ in range(r.randint(2,6))]+[g.use(V,O) for _ in range(r.randint(1,2))]
    body=TOP+'struct P { x: T, y: T }\n'
    body+=f'''fn f(n: usize, m: usize, i: usize, k: usize, c: bool, d: bool) -> unit {{
 let h1 = match try_heap_array<u8>(n) {{ None => {{ return unit; }}, Some(z) => {{ z }}, }};
 let h2 = match try_heap_array<u8>(m) {{ None => {{ release_heap(h1); return unit; }}, Some(z) => {{ z }}, }};
 let a = mk(h1, {ini[0]}); let b = T {{ d: h2, u: {ini[1]} }};
 '''+'\n '.join(s for s,_ in L)+'\n '+' '.join(f'end({o});' for o in O)+'\n unit\n}\n'
    X=list(itertools.product((0,1,3,5),(0,1,3),(0,1,2,4),(0,1,3,6),(True,False),(True,False))); bad=None
    for n,m,i,k,c,d in X:
        e=dict(n=n,m=m,i=i,k=k,c=c,d=d); w={'n':n,'m':m,'k':k,'usize(0)':0}; e['a']=[n,w[ini[0]]]; e['b']=[m,w[ini[1]]]
        try:
            for _,f in L: f(e)
        except Bad: bad=(n,m,i,k,c,d); break
    calls=' '.join(f'f(usize({n}), usize({m}), usize({i}), usize({k}), {str(c).lower()}, {str(d).lower()});' for n,m,i,k,c,d in random.Random(seed).sample(X,6))
    return body+'fn main() -> unit { unit }\n',bad,body+f'fn main() -> unit {{ {calls} unit }}\n'
def chk(k,s):
    q=subprocess.run([k,'--check','/dev/stdin'],input=s.encode(),capture_output=True,timeout=60); t=(q.stdout+q.stderr).decode(errors='replace')
    return 'OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'P3-INTERNAL' in t or 'Sanitizer' in t else t[t.find('[')+1:t.find(']')]
def native(k,s):
    with tempfile.TemporaryDirectory() as d:
        q=subprocess.run([k,'/dev/stdin'],input=s.encode(),capture_output=True)
        if q.returncode: t=q.stderr.decode(); return 'C17 '+t[t.find('[')+1:t.find(']')]
        open(d+'/x.c','wb').write(q.stdout)
        if subprocess.run(['gcc-14','-std=c17','-O0','-w','-fsanitize=address,undefined',d+'/x.c','-o',d+'/x'],capture_output=True).returncode: return 'CCFAIL'
        q=subprocess.run([d+'/x'],capture_output=True); return 'run' if q.returncode==0 and not q.stderr else 'BADRUN'
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); ks=sys.argv[3:]; t0=time.time(); lim=float(os.environ.get('SEC','50'))
    if b==a+1: x=gen(a); print(x[0],x[1],[chk(k,x[0]) for k in ks]); sys.exit()
    def one(s):
        if time.time()-t0>lim: return None
        x=gen(s); v=[chk(k,x[0]) for k in ks]; return s,'bad' if x[1] else 'good',v,native(ks[0],x[2]) if os.environ.get('NAT') and v[0]=='OK' and not x[1] else ''
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex: R=[x for x in ex.map(one,range(a,b)) if x]
    print('ran',len(R))
    for i,k in enumerate(ks): print('==',k,collections.Counter((x[1],x[2][i]) for x in R).most_common(9)); print('  FALSEACCEPT',[x[0] for x in R if x[1]=='bad' and x[2][i]=='OK'][:10],'CRASH',[x[0] for x in R if x[2][i]=='CRASH'][:5])
    print('NATIVE',collections.Counter(x[3] for x in R),[x[0] for x in R if x[3] not in ('','run')][:5])
