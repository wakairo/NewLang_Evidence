"""両方の腕（か、くり返しの出口）が同じ形で書く時の合流。腕ごとの新しい値は、番号が同じになりうる（EdgesParted が防ぐ物）。python3 botharms.py newlangc…
悪 = どちらかの腕で 0 になりうる。良 = 書くのは別の所か、両方とも 0 でない"""
import sys,subprocess,itertools,tempfile
from keptfuzz import HEAD
P=['p@x','p@y','p@t','g@z','g@w']; T={}
def prog(body,kind):
    b='let g = p@q; '+body
    if kind=='match': f='fn h(v: ref<write,S>, n: usize, m: usize) -> usize { match v { A(p) => { '+b+' }, B(k) => { n }, C => { m }, } }\n'
    elif kind=='引数': f='fn h(p: ref<write,R>, n: usize, m: usize) -> usize { '+b+' }\n'
    else: f='fn h(n: usize, m: usize, a: usize) -> usize { let v = S::A(R { x: a, y: a, q: Q { z: a, w: a }, t: a }); loan_write(v) { |x| match x { A(p) => { '+b+' }, B(k) => { n }, C => { m }, } } }\n'
    return HEAD+f+'fn main() -> unit { unit }\n'
S={'store':lambda q,v:f'store({q}, {v});','put':lambda q,v:f'put({q}, {v});'}
for kind,k,w in itertools.product(('match','引数','local'),P,P):
    for sn,st in S.items():
        for v1,v2 in (('usize(0)','usize(5)'),('usize(5)','usize(0)'),('n','m'),('usize(5)','usize(6)'),('n','n')):
            for form in ('if','入れ子','match'):
                a,b=st(w,v1),st(w,v2)
                c={'if':f'if (n < m) {{ {a} unit }} else {{ {b} unit }};','入れ子':f'if (n < m) {{ {a} unit }} else {{ if (n > usize(9)) {{ {b} unit }} else {{ {a} unit }} }};','match':f'let ov = if (n < m) {{ Option<usize>::Some(n) }} else {{ Option<usize>::None }}; match ov {{ None => {{ {a} unit }}, Some(u_1) => {{ {b} unit }}, }};'}[form]
                bad=k==w and not (v1=='usize(5)' and v2=='usize(6)')
                T[f'{"悪" if bad else "良"} {kind} {k} {w} {sn} {v1},{v2} {form}']=prog(f'if (read({k}) != usize(0)) {{ {c} usize(100) / read({k}) }} else {{ n }}',kind)
from concurrent.futures import ThreadPoolExecutor
def ck(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h: h.write(t); h.flush(); q=subprocess.run([k,'--check',h.name],capture_output=True,text=True); return q.returncode,q.stderr
for K in sys.argv[1:]:
    c={}; sh=0
    with ThreadPoolExecutor(4) as x:
        for n,(rc,e) in zip(T,x.map(lambda t:ck(K,t),T.values())):
            z=n[0]+('受理' if not rc else '断る'); c[z]=c.get(z,0)+1
            if z in('悪受理','良断る') and sh<4: sh+=1; print(n,e.split('error')[-1][:110].strip())
    print(K,len(T),c)
