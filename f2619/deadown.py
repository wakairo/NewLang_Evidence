"""deadarm.py と同じ形で、来ない枝の中の誤りが持ち主の誤り（使った後に使う、返し忘れる、片方の枝だけで終わらせる、くり返しから持ち主を残して出る）。
python3 deadown.py 基準 候補 種 本数"""
import sys,random,collections
sys.argv=[sys.argv[0]]+sys.argv[1:]
import deadarm as d
from concurrent.futures import ProcessPoolExecutor
P=d.P+'struct B { d: LifetimeDomain, n: usize }\nfn eat(b: B) -> usize { let B { d: d, n: n } = b; finalize_domain(d); n }\nfn mk(n: usize) -> B { B { d: lifetime_domain(), n: n } }\n'
KN=[('定数','usize(3)','{r} > usize(3)'),('直和','x','{r} > x'),('余り','x % usize(4)','{r} > usize(3)')]
def gen(r):
    n,b,c=r.choice(d.REL+KN); t=P+f'fn f(x: usize, y: usize) -> usize {{ {b} }}\n'; f='f'
    if r.random()<.3: t+='fn f1(x: usize, y: usize) -> usize { let q = f(x, y); q }\n'; f='f1'
    cond=c.format(r='r'); pre=f'let r = {f}(x, y);'+r.choice(['','',f' let r2 = {f}(y, x);'])
    k=r.randrange(12)
    b=[f'let b = mk(x); let q = eat(b); if ({cond}) {{ let z = eat(b); unit }} else {{ unit }}; r',
    f'if ({cond}) {{ let b = mk(x); unit }} else {{ unit }}; r',
    f'let b = mk(x); if ({cond}) {{ return r; }} else {{ unit }}; let q = eat(b); r',
    f'let b = mk(x); if ({cond}) {{ let z = eat(b); unit }} else {{ unit }}; let q = eat(b); r',
    f'let b = mk(x); if ({cond}) {{ unit }} else {{ let z = eat(b); unit }}; r',
    f'let b = mk(x); let k = loop (i = usize(0)) {{ if ({cond}) {{ let z = eat(b); break i; }} else {{ unit }}; if (i > usize(2)) {{ break i; }} else {{ unit }}; continue(i + usize(1)); }}; let q = eat(b); r',
    f'let b = mk(x); let k = loop (i = usize(0)) {{ if ({cond}) {{ return r; }} else {{ unit }}; if (i > usize(2)) {{ break i; }} else {{ unit }}; continue(i + usize(1)); }}; let q = eat(b); r',
    f'let k = loop (i = usize(0)) {{ if ({cond}) {{ let b = mk(x); break i; }} else {{ unit }}; if (i > usize(2)) {{ break i; }} else {{ unit }}; continue(i + usize(1)); }}; r',
    f'let b = mk(x); let o = if ({cond}) {{ Option<usize>::None }} else {{ Option<usize>::Some(r) }}; match o {{ None => {{ r }}, Some(t) => {{ eat(b) }}, }}',
    f'let b = mk(x); let k = {cond}; if (k) {{ let z = eat(b); unit }} else {{ unit }}; let q = eat(b); r',
    f'let b = mk(x); if ({cond}) {{ let z = eat(b); assert(false); return r; }} else {{ unit }}; let q = eat(b); r',
    f'let b = mk(x); let q = eat(b); let m = x + usize(0); if ({cond}) {{ let z = usize(0) - usize(1); let w = eat(b); return r; }} else {{ unit }}; r'][k]
    t+=f'fn m(x: usize, y: usize) -> usize {{ {pre} {b} }}\n'
    t+='fn main() -> unit { let a = m(usize(7), usize(3)); let b = m(usize(2), usize(9)); unit }\n' if r.random()<.7 else 'export(c) fn go(x: usize, y: usize) -> usize { m(x, y) }\n'
    return (n,k),t
def one(s): k,t=gen(random.Random(s)); return s,k,t,d.ck(sys.argv[1],t),d.ck(sys.argv[2],t)
if __name__=='__main__':
    s,n=int(sys.argv[3]),int(sys.argv[4]); c=collections.Counter(); w=collections.Counter(); g=0
    with ProcessPoolExecutor(2) as ex:
        for s,k,t,a,b in ex.map(one,range(s,s+n),chunksize=10):
            c[('通す' if not a[0] else '断る')+'→'+('通す' if not b[0] else '断る')]+=1; c['診断が違う']+=bool(a[0] and a!=b); w[a[1].split('[')[-1].split(']')[0]]+=1
            if (a[0]==0)!=(b[0]==0) and g<4: g+=1; print('!!!',s,k,a,b); print(t)
    print(dict(c),w.most_common(8))
