"""合流の後に残す事実（join_copy_sum）と、配列まるごとの書込み（PR 2624）を狙う乱数。python3 keptfuzz.py 種 本数 候補 [基準]
知る（if の条件）→ 書く（片方の腕、関数、丸ごと、くり返し）→ 知った事に頼る計算、を重ねる。受理した物はライブラリにして、clang の
あふれと0の割り算の trap をつけ、入力2万通りで動かす。止まれば !!! 誤受理。基準を渡すと、失う受理と新しく通る物も数える"""
import sys,random,subprocess,tempfile,os,collections
from concurrent.futures import ProcessPoolExecutor
U=lambda n:f'usize({n})'
HEAD='''struct Q { z: usize, w: usize }
struct R { x: usize, y: usize, q: Q, t: usize }
sum S { A(R), B(usize), C, }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v); }
fn pq(r: ref<write,Q>, v: usize) -> unit { store(r@w, v); }
fn pr(r: ref<write,R>, v: usize) -> unit { store(r@t, v); }
fn prx(r: ref<write,R>, v: usize) -> unit { let g = r@q; store(g@z, v); }
fn wq(r: ref<write,Q>, v: usize) -> unit { store(r, Q { z: v, w: v }); }
fn mayb(r: ref<write,R>, v: usize) -> unit { if (v > usize(3)) { store(r@x, v); } else { unit }; }
'''
ARR='''fn all(r: ref<write,Array<usize,3>>, a: Array<usize,3>) -> unit { store(r, a) }
fn cp(r: ref<write,Array<usize,3>>, o: ref<read,Array<usize,3>>) -> unit { store(r, read(o)) }
fn swp(r: ref<write,Array<usize,3>>, o: ref<write,Array<usize,3>>) -> unit { let t = read(r); store(r, read(o)); store(o, t) }
fn rep(r: ref<write,Array<usize,3>>, a: Array<usize,3>) -> Array<usize,3> { replace(r, a) }
fn mayall(r: ref<write,Array<usize,3>>, a: Array<usize,3>, n: usize) -> unit { if (n > usize(3)) { store(r, a) } else { unit } }
'''
class G:
    def __init__(g,s): g.r=random.Random(s); g.n=0; g.arr=g.r.random()<.5
    def nm(g,p): g.n+=1; return f'{p}_{g.n}'
    def pl(g): return g.r.choice([f'element({o}, {U(k)})' for o in('ox','oy') for k in range(3)] if g.arr else ['p@x','p@y','p@t','g@z','g@w','p@x','p@y'])
    def at(g,V): return g.r.choice(V+[U(g.r.choice([0,1,2,5,9]))])
    def ex(g,V): return g.at(V) if g.r.random()<.6 else f'read({g.pl()})'
    def A3(g,V): return f'Array<usize,3>{{{g.ex(V)}, {g.ex(V)}, {g.ex(V)}}}'
    def lets(g,V,n):   # ex の値を先に変数に置く
        o='';W=[]
        for _ in range(n): v=g.nm('e'); o+=f'let {v} = {g.ex(V)}; '; W.append(v)
        return o,W
    def write(g,V):
        r=g.r
        if g.arr:
            a,b=r.choice(['xy','yx']); l,W=g.lets(V,3); A=f'Array<usize,3>{{{W[0]}, {W[1]}, {W[2]}}}'
            return l+r.choice([f'store({a}, {A});',f'store({a}, read({b}));',f'all({a}, {A});',f'cp({a}, {b});',f'swp({a}, {b});',f'let {g.nm("d")} = rep({a}, {A});',f'let {g.nm("d")} = replace({a}, {A});',f'mayall({a}, {A}, {W[0]});',f'store({g.pl()}, {W[0]});',f'put({g.pl()}, {W[0]});'])
        l,W=g.lets(V,4)
        return l+r.choice([f'store({g.pl()}, {W[0]});']*3+[f'put({g.pl()}, {W[0]});']*2+[f'pq(g, {W[0]});',f'pr(p, {W[0]});',f'prx(p, {W[0]});',f'wq(g, {W[0]});',f'mayb(p, {W[0]});',f'store(g, Q {{ z: {W[0]}, w: {W[1]} }});',f'store(p, R {{ x: {W[0]}, y: {W[1]}, q: Q {{ z: {W[2]}, w: {W[3]} }}, t: {W[0]} }});',f'let {g.nm("d")} = replace(g, Q {{ z: {W[0]}, w: {W[1]} }});'])
    def mut(g,V,d=0):
        r=g.r; q=r.random(); w=lambda: g.write(V) if d or r.random()<.8 else g.mut(V,d+1)
        c=f'{r.choice(["n","m"])} {r.choice(["<",">","=="])} {g.at(V)}'
        if q<.5: a,b=w(),r.choice(['','',w()]); a,b=(a,b) if r.random()<.5 else (b,a); return f'if ({c}) {{ {a} unit }} else {{ {b} unit }};'
        if q<.75: return w()
        if q<.88: i=g.nm('i'); return f'loop ({i} = usize(0)) {{ if ({i} < usize(3)) {{ {w()} continue({i} + usize(1)); }} else {{ break unit; }} }};'
        i=g.nm('b'); return f'let {i} = {{ {w()} {c} }}; if ({i}) {{ {w()} unit }} else {{ unit }};'
    def block(g,V,d):
        r=g.r; o=''; V=list(V)
        for _ in range(r.randint(1,2)):
            if r.random()<.4: o+=g.mut(V)+' '
            if r.random()<.3: v=g.nm('s'); o+=f'let {v} = read({g.pl()}); '; V.append(v)
            a,b=g.pl(),g.pl(); k=r.choice(['le','nz','lt','le','eq'])
            va=r.random()<.3; A,B=f'read({a})',f'read({b})'
            if va: v=g.nm('s'); o+=f'let {v} = {A}; '; A=v; V.append(v)
            C={'le':f'{A} <= {B}','nz':f'{A} != usize(0)','lt':f'{A} < usize(9)','eq':f'{A} == usize(4)'}[k]
            use={'le':f'{B} - {A}','nz':f'usize(100) / {A}','lt':f'{A} + usize(1)','eq':f'usize(5) - {A}'}[k]
            u=g.nm('u'); inner=''.join(g.mut(V)+' ' for _ in range(r.choice([0,1,1,1,2])))
            if d and r.random()<.35: inner+=g.block(V,d-1)+' '
            o+=f'if ({C}) {{ {inner}let {u} = {use}; unit }} else {{ unit }}; '
        return o
    def text(g):
        r=g.r; B=g.block(['n','m'],1)
        if g.arr:
            f='fn h(x: ref<write,Array<usize,3>>, y: ref<write,Array<usize,3>>, n: usize, m: usize) -> usize { let ox = array_span(x); let oy = array_span(y); '+B+'n }\n'
            same=r.random()<.25
            m=('fn h2(w: ref<write,Array<usize,3>>, n: usize, m: usize) -> usize { h(w, w, n, m) }\n' if same else '')
            return HEAD+ARR+f+m+'export(c) fn go(a: usize, b: usize, c: usize, d: usize, n: usize, m: usize) -> usize { let v = Array<usize,3>{a, b, c}; let u = Array<usize,3>{d, a, b}; '+('loan_write(v) { |x| h2(x, n, m) }' if same else 'loan_write(v) { |x| loan_write(u) { |y| h(x, y, n, m) } }')+' }\n'
        q=r.random(); init='S::A(R { x: a, y: b, q: Q { z: c, w: d }, t: a })'
        body='let g = p@q; '+B+'n'
        if q<.5: f='fn h(v: ref<write,S>, n: usize, m: usize) -> usize { match v { A(p) => { '+body+' }, B(k) => { n }, C => { m }, } }\n'; c='loan_write(v) { |x| h(x, n, m) }'
        elif q<.75: f='fn i(p: ref<write,R>, n: usize, m: usize) -> usize { '+body+' }\nfn h(v: ref<write,S>, n: usize, m: usize) -> usize { match v { A(p) => { i(p, n, m) }, B(k) => { n }, C => { m }, } }\n'; c='loan_write(v) { |x| h(x, n, m) }'
        else: f=''; c='loan_write(v) { |x| match x { A(p) => { '+body+' }, B(k) => { n }, C => { m }, } }'
        return HEAD+f+'export(c) fn go(a: usize, b: usize, c: usize, d: usize, n: usize, m: usize) -> usize { let v = if (n < usize(7)) { '+init+' } else { '+r.choice([init,'S::B(n)','S::C'])+' }; '+c+' }\n'
DR='''#include "x.h"
#include <stdlib.h>
#include <signal.h>
static uint64_t v[6]; 
static uint64_t R(void){ switch(rand()%8){case 0:return UINT64_MAX-rand()%3; case 1:return rand()%100; default:return rand()%11;} }
int main(){ srand(5); for(int i=0;i<20000;i++){ for(int j=0;j<6;j++) v[j]=R(); go(v[0],v[1],v[2],v[3],v[4],v[5]); } return 0; }'''
def one(j):
    s,K=j; t=G(s).text(); D=tempfile.mkdtemp(prefix='kf'); f=D+'/a.nl'; open(f,'w').write(t); o=[]
    for k in K: q=subprocess.run([k,'--check',f],capture_output=True,text=True); o.append((q.returncode,q.stderr))
    b=''
    if o[0][0]==0:
        os.mkdir(D+'/l'); q=subprocess.run([K[0],'--emit-c-library',D+'/l/x',f],capture_output=True,text=True)
        if q.returncode: b='Cにならない '+q.stderr[:200]
        else:
            open(D+'/l/d.c','w').write(DR); q=subprocess.run(['clang-18','-O1','-w','-fsanitize=unsigned-integer-overflow,integer-divide-by-zero','-fsanitize-trap=all','x.c','d.c','-o','d'],cwd=D+'/l',capture_output=True,text=True)
            b='組めない '+q.stderr[:200] if q.returncode else '!!! 誤受理' if subprocess.run([D+'/l/d'],capture_output=True).returncode else ''
    subprocess.run(['rm','-rf',D]); return s,t,o,b,G(s).arr
if __name__=='__main__':
    s,n=int(sys.argv[1]),int(sys.argv[2]); K=sys.argv[3:]; c=collections.Counter(); w=collections.Counter()
    with ProcessPoolExecutor(4) as x:
        for s,t,o,b,arr in x.map(one,[(s+i,K) for i in range(n)],chunksize=8):
            k='配列' if arr else '直和'; c[k+(' 受理' if not o[0][0] else ' 断る')]+=1
            if b: c[b[:8]]+=1; print(b,s); c[b[:8]]<3 and print(t[len(HEAD):])
            if o[0][0]: w[o[0][1].split('error')[-1].split('[')[1].split(']')[0] if '[' in o[0][1] else o[0][1][:80]]+=1
            if o[0][0] not in(0,3): print('異常',s,o[0])
            if len(o)>1 and (o[0][0]==0)!=(o[1][0]==0): c[k+(' 新しく通る' if o[0][0]==0 else ' 失う')]+=1; o[0][0] and print('失う',s)
    print(dict(c)); print(w.most_common(12))
