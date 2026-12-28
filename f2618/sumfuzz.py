"""借りた直和の中身のstruct（入れ子も）の欄を取った後に、欄、中のstruct、中身の全体、直和の全体、外の直和、配列の要素を書き換える、の乱数（PR 2618）。
python3 sumfuzz.py newlangc 種 本数 [基準]。動かし方は ownfuzz.py と同じ"""
import sys,random,collections
from concurrent.futures import ProcessPoolExecutor
import ownfuzz
D='''struct I { u: usize, v: usize }
struct J { i: I, w: usize, f: bool }
sum S { E, P(J), Q(usize) }
sum T { Z, K(S), N(I) }
fn wn(p: ref<write,usize>, x: usize) -> usize { store(p, x); x }
fn wi(p: ref<write,I>, x: usize) -> usize { let y = read(p@v); store(p@u, x); y }
fn wj(p: ref<write,J>, x: usize) -> usize { let y = p@i; store(y@v, x); read(p@w) }
fn ws(r: ref<write,S>, x: usize) -> usize { match r { E => { unit }, P(p) => { store(p@w, x) }, Q(t) => { store(t, x) }, }; x }
fn rs(r: ref<read,S>) -> usize { match r { E => { usize(0) }, P(p) => { read(p@w) }, Q(t) => { read(t) }, } }
'''
class G(ownfuzz.G):
    def J(s,V): return f'J {{ i: {s.I(V)}, w: {s.e(V)}, f: {s.cmp(V)} }}'
    def I(s,V): return f'I {{ u: {s.e(V)}, v: {s.e(V)} }}'
    def S(s,V): return s.r.choice(['S::E',f'S::Q({s.e(V)})',f'S::P({s.J(V)})',f'S::P({s.J(V)})'])
    def write(s,env,V):
        """env は (ref の名前, 種) の並び。どれか1つに書く"""
        L=[e for e in env if e[1] not in 'ST']; n,k=s.r.choice(L if L and s.p(.94) else env); z=s.n(); call=s.p(.25)
        if k=='S':
            if call: V.append(z); return f'let {z} = ws({n}, {s.e(V[:-1])});'
            return f'store({n}, {s.S(V)});'
        if k=='T': return f'store({n}, {s.r.choice(["T::Z","T::K("+s.S(V)+")","T::N("+s.I(V)+")"])});'
        if k=='J':
            if call: V.append(z); return f'let {z} = wj({n}, {s.e(V[:-1])});'
            q=s.r.random(); 
            if q<.3: return f'store({n}, {s.J(V)});'
            if q<.6: return f'store({n}@i, {s.I(V)});'
            if q<.7: return f'store({n}@f, {s.cmp(V)});'
            return f'store({n}@w, {s.e(V)});'
        if k=='I':
            if call: V.append(z); return f'let {z} = wi({n}, {s.e(V[:-1])});'
            return s.r.choice([f'store({n}, {s.I(V)});',f'store({n}@{s.r.choice("uv")}, {s.e(V)});'])
        if call: V.append(z); return f'let {z} = wn({n}, {s.e(V[:-1])});'
        if s.p(.3): V.append(z); return f'let {z} = replace({n}, {s.e(V[:-1])});'
        return f'store({n}, {s.e(V)});'
    def body(s,env,V,k):
        """整数の場所を1つ決めて、確かめて、書いて、読み直して使う"""
        r=s.r; b=''; env=list(env); V=list(V)
        for _ in range(k):
            n,t=r.choice(env[-3:]); z=s.n('t')
            if t=='J' and s.p(.6): b+=f'let {z} = {n}@i; '; env.append((z,'I')); n,t=z,'I'; z=s.n('t')
            if t in 'JI' and s.p(.6): b+=f'let {z} = {n}@{"w" if t=="J" else r.choice("uv")}; '; env.append((z,'U')); n,t=z,'U'
            U=[e for e in env if e[1]=='U'] or None
            if not U: b+=s.write(env,V)+' '; continue
            n=(n if t=='U' else r.choice(U)[0]); m=s.e(V); z=s.n(); w=''; W=V+[]; q=r.random()
            for _ in range(r.choice([0,1,1,2])):
                x=s.write(env,W) if s.p(.8) else f'if ({s.cmp(W)}) {{ {s.write(env,list(W))} unit }} else {{ unit }};'; w+=x+' '
            b+=f'if (read({n}) {r.choice(["<","<="])} {m}) {{ {w}let {z} = read({n}); {s.risk(W,f"{z} <= {m}",f"{m} - {z}")} store({n}, {W[-1]}); unit }} else {{ unit }}; '
            if s.p(.3): b+=s.write(env,V)+' '
        return b
    def onS(s,n,env,V):
        r=s.r; env=env+[(n,'S')]; p,q=s.n('p'),s.n('q')
        return f'match {n} {{ E => {{ {s.write(env,list(V)) if s.p(.3) else ""} unit }}, P({p}) => {{ {s.body(env+[(p,"J")],V,r.choice([1,1,2]))} unit }}, Q({q}) => {{ {s.body(env+[(q,"U")],V,1)} unit }}, }}'
    def rdS(s,o,V):
        """外から値で読み直す"""
        z=s.n(); V.append(z); a,b=s.n('p'),s.n('q')
        return s.r.choice([f'let {z} = loan_read({o}) {{ |r| rs(r) }};',f'let {z} = loan_read({o}) {{ |r| match r {{ E => {{ usize(0) }}, P({a}) => {{ let y = {a}@i; read(y@u) }}, Q({b}) => {{ read({b}) }}, }} }};'])
    def prog(s):
        r=s.r; V=['a','e']; t=''; T=D
        def init(): return r.choice([f'S::P(J {{ i: I {{ u: a, v: e }}, w: a, f: c }})','S::Q(a)',f'if (c) {{ S::P(J {{ i: I {{ u: usize(1), v: a }}, w: e, f: c }}) }} else {{ S::Q(e) }}'])
        for _ in range(r.choice([1,2,3])):
            k=r.random(); w,x=s.n('r'),s.n('r')
            if k<.4: x=f'loan_write(o) {{ |{w}| {s.onS(w,[],V)} }};'
            elif k<.7: x=f'loan_write(k) {{ |{w}| match {w} {{ Z => {{ unit }}, K({x}) => {{ {s.onS(x,[(w,"T")],V)} }}, N({x}n) => {{ {s.body([(w,"T"),(x+"n","I")],V,1)} unit }}, }} }};'
            elif k<.76:
                i,j=r.choice(['usize(0)','usize(1)']),r.choice(['usize(0)','usize(1)'])
                x=f'loan_write(m) {{ |{w}| let s{w} = array_span({w}); let e{w} = element(s{w}, {i}); let g{w} = element(s{w}, {j}); {s.onS("e"+w,[("g"+w,"S")],V)} }};'
            else: x=f'loan_write(o) {{ |{w}| store({w}, {s.S(V)}) }};'
            if s.p(.2): i=s.n('ix'); x=f'loop ({i} = usize(0)) {{ if ({i} >= usize(2)) {{ break unit; }} else {{ unit }}; {x} continue({i} + usize(1)); }};'
            t+=x+'\n  '
            if s.p(.4): t+=s.rdS('o',V)+'\n  '
        return T+f'''export(c) fn go(a: usize, e: usize, c: bool) -> usize {{
  let o = {init()}; let k = T::K({init()}); let m = Array<S,2>{{{init()}, {init()}}};
  {t}{r.choice(V)}
}}
'''
def one(j):
    K,base,seed=j; t=G(random.Random(seed)).prog(); return ownfuzz.run(K,base,seed,t)
if __name__=='__main__': ownfuzz.main(one)
