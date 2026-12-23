"""Cycle 4: loops that update outer variables, fields, structs, sums and two arrays, carry a struct and a sum,
return from the body, and run in a helper through refs. Independent evaluator; f is run for x 0..255, k 0..3.
Arrays m and n reach f through ref formals; the caller divides by an element afterwards. Usage: lp5.py COMPILER TAG FROM TO"""
import random,subprocess,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
class Ret(Exception): pass
def ck(v):
    if not 0<=v<=255: raise Bad()
    return v
def dv(a,b):
    if b==0: raise Bad()
    return a//b
def ix(i,n):
    if not 0<=i<n: raise Bad()
    return i
H="""struct P { a: u8, b: u8 }
sum S { A, B(u8), C(P) }
"""
KS=[0,1,1,2,3,3,4,5,9,20,200,254,255]
class G:
    """State: a (u8), p (struct), q (sum), m,n (arrays of 3), carries w (u8), wp (struct), wq (sum)."""
    def __init__(s,seed):
        s.r=random.Random(seed); s.n=0; s.pk=[]; s.py=[]; s.d=1; s.v=['x']; s.mut=['a','p@a','p@b']; s.loopd=0; s.helper=s.r.random()<.3
        k=s.r.choice
        s.o(f'let a = u8({s.K()});',f'a = {s.last}')
        k1,k2=k(KS),k(KS); s.o(f'let p = P {{ a: u8({k1}), b: u8({k2}) }};',f'p = [{k1},{k2}]')
        t=s.sumv(); s.o(f'let q = {t[0]};',f'q = {t[1]}')
        s.init=[[k(KS) for _ in range(3)] for _ in 'mn']; s.j=(k('mn'),s.r.randrange(3))
        for _ in range(s.r.randrange(0,2)): s.st()
        s.loop()
        for _ in range(s.r.randrange(0,3)): s.st()
        e=s.ar(); s.o(f'let z = {e[0]};',f'z = {e[1]}'); s.o('z','return z')
    def o(s,k,p): s.pk.append('  '*s.d+k); s.py.append('  '*s.d+p)
    def K(s): s.last=s.r.choice(KS); return s.last
    def f(s,p): s.n+=1; return p+str(s.n)
    def a(s):
        if s.r.random()<.4: k=s.K(); return f'u8({k})',str(k)
        v=s.r.choice(s.v[-5:]+['a','x']); return v,v
    def c(s): k=s.K(); v=s.r.choice(s.v[-4:]+['a','x']); op=s.r.choice(['<','<','>','==','<=','!=']); return f'{v} {op} u8({k})',f'{v} {op} {k}'
    def ar(s):
        v=s.r.choice(s.v[-4:]+['a','x']); q=s.r.random()
        if q<.45: k=s.r.choice([1,1,2,3]); return f'{v} + u8({k})',f'ck({v}+{k})'
        if q<.65: return f'{v} - u8(1)',f'ck({v}-1)'
        return f'u8(100) / {v}',f'dv(100,{v})'
    def sumv(s):
        q=s.r.random(); e=s.a(); g=s.a()
        if 'a' in(e[0],g[0]) and s.d==1 and not s.pk: e=g=('x','x')
        if q<.3: return 'S::A','None'
        if q<.7: return f'S::B({e[0]})',f'("B",{e[1]})'
        return f'S::C(P {{ a: {e[0]}, b: {g[0]} }})',f'("C",{e[1]},{g[1]})'
    def wr(s):
        q=s.r.random(); e=s.a(); g=s.a(); w=s.r.choice(['store','replace'])
        def L(pl,v):
            if w=='store': return f'loan_write({pl}) {{ |r| store(r, {v}) }};'
            z=s.f('old'); return f'let {z} = loan_write({pl}) {{ |r| replace(r, {v}) }};'
        t=s.f('t')
        if q<.25: s.o(f'let {t} = {e[0]};',f'{t} = {e[1]}'); s.o(L('a',t),f'a = {t}')
        elif q<.45: f=s.r.choice('ab'); s.o(L('p@'+f,e[0]),f'p["ab".index("{f}")] = {e[1]}')
        elif q<.6: s.o(L('p',f'P {{ a: {e[0]}, b: {g[0]} }}'),f'p = [{e[1]},{g[1]}]')
        elif q<.8: z=s.sumv(); s.o(L('q',z[0]),f'q = {z[1]}')
        else:
            nm=s.r.choice('mn'); i=s.r.randrange(3)
            s.o(f'store(element(array_span({nm}), usize({i})), {e[0]});',f'{nm}[{i}] = {e[1]}')
    def rd(s):
        q=s.r.random(); v=s.f('v')
        if q<.25: f=s.r.choice('ab'); s.o(f'let {v} = p@{f};',f'{v} = p["ab".index("{f}")]')
        elif q<.5:
            w=s.f('w'); k=s.K(); k2=s.r.choice('ab'); sb=s.r.choice(['q']+s.sc) if s.loopd else 'q'
            s.o(f'let {v} = match {sb} {{ A => {{ u8({k}) }}, B({w}) => {{ {w} }}, C({w}p) => {{ let {w}z = {w}p@{k2}; {w}z }}, }};',f'{v} = {k} if {sb} is None else {sb}[1] if {sb}[0]=="B" else {sb}[1+"ab".index("{k2}")]')
        elif q<.65 and s.loopd and s.pc: f=s.r.choice('ab'); s.o(f'let {v} = {s.pc[0]}@{f};',f'{v} = {s.pc[0]}["ab".index("{f}")]')
        elif q<.8: nm=s.r.choice('mn'); i=s.r.randrange(3); s.o(f'let {v} = read(element(array_span({nm}), usize({i})));',f'{v} = {nm}[{i}]')
        else:
            c=s.c(); l=s.ar(); r=s.a(); s.o(f'let {v} = if ({c[0]}) {{ {l[0]} }} else {{ {r[0]} }};',f'{v} = {l[1]} if {c[1]} else {r[1]}')
        s.v.append(v)
    def st(s):
        q=s.r.random()
        if q<.35: s.rd()
        elif q<.7: s.wr()
        else:
            c=s.c(); s.o(f'if ({c[0]}) {{',f'if {c[1]}:'); s.d+=1; sv=s.v[:]
            for _ in range(s.r.randrange(1,3)): (s.wr if s.r.random()<.7 else s.rd)()
            z=s.r.random()
            if s.loopd and z<.45:
                if z<.15: e=s.a(); s.o(f'return {e[0]};',f'return {e[1]}')
                elif z<.3: s.leave()
                else: s.cont()
            else: s.o('unit','pass')
            s.v=sv; s.d-=1; s.o('} else { unit };','pass')
    def leave(s): e=s.a(); s.o(f'break {e[0]};',f'{s.out} = {e[1]}; break')
    def cont(s):
        e=s.ar() if s.r.random()<.3 else s.a(); K=[e[0]]; Y=[e[1]]
        if s.pc:
            if s.r.random()<.3: K.append(s.pc[0]); Y.append(s.pc[0])
            else: g,h=s.a(),s.a(); K.append(f'P {{ a: {g[0]}, b: {h[0]} }}'); Y.append(f'[{g[1]},{h[1]}]')
        if s.sc: z=s.sumv() if s.r.random()<.7 else (s.sc[0],s.sc[0]); K.append(z[0]); Y.append(z[1])
        L=[s.w]+s.pc+s.sc
        s.o(f'continue({s.i} + usize(1), {", ".join(K)});',f'{", ".join(L)}, = {", ".join(Y)},; {s.i} += 1; continue')
    def loop(s):
        s.i=s.f('i'); s.w=s.f('w'); s.out=s.f('o'); sv=s.v[:]; s.pc=[s.f('wp')] if s.r.random()<.5 else []; s.sc=[s.f('wq')] if s.r.random()<.5 else []
        e=s.a(); I=[f'{s.i} = usize(0)',f'{s.w} = {e[0]}']; Y=[f'{s.i} = 0',f'{s.w} = {e[1]}']
        if s.pc: g=s.a(); k=s.K(); I.append(f'{s.pc[0]} = P {{ a: {g[0]}, b: u8({k}) }}'); Y.append(f'{s.pc[0]} = [{g[1]},{k}]')
        if s.sc: z=s.sumv(); I.append(f'{s.sc[0]} = {z[0]}'); Y.append(f'{s.sc[0]} = {z[1]}')
        s.o(f'let {s.out} = loop ({", ".join(I)}) {{','; '.join(Y)); s.py.append('  '*s.d+'while True:'); s.d+=1; s.loopd=1; s.v.append(s.w)
        s.o(f'if ({s.i} < k) {{',f'if {s.i} < k:'); s.d+=1
        for _ in range(s.r.randrange(2,6)): s.st()
        s.cont(); s.d-=1; s.v=sv+[s.w]; s.o('} else {','else:'); s.d+=1; s.leave(); s.d-=1; s.o('}','pass')
        s.d-=1; s.loopd=0; s.o('};','pass'); s.v=sv+[s.out]
def prog(g,want):
    ns=dict(ck=ck,dv=dv); py=[l for l in g.py]
    exec("def f(x,k,m,n):\n"+'\n'.join(py),ns); f0=ns['f']; bad=0
    def F(x,k):
        m,n=[list(z) for z in g.init]; z=f0(x,k,m,n); q=dv(100,(m if g.j[0]=='m' else n)[g.j[1]]); F.st=(m,n); return q if z<9 else z
    for x in range(256):
        for k in range(4):
            try: F(x,k)
            except Bad: bad+=1
    if want=='legal' and bad or want=='rare' and not 0<bad<=60: return None
    m=''
    if not bad:
        for j in range(12):
            x=g.r.choice([0,1,3,9,255,g.r.randrange(256)]); k=j%4; m+=f"let r{j} = f(u8({x}), usize({k})); assert(r{j} == u8({F(x,k)})); "
    elif g.r.random()<.5:
        for x in range(256):
            try: F(x,1)
            except Bad: continue
            m=f"let r = f(u8({x}), usize(1)); "; break
    A="ref<write, Array<u8, 3>>"; I=''.join(f"let {q} = Array<u8, 3>{{{', '.join(f'u8({z})' for z in g.init[i])}}}; " for i,q in enumerate('mn'))
    G=f"fn f(x: u8, k: usize) -> u8 {{ {I}let z = loan_write(m) {{ |a| loan_write(n) {{ |b| body(x, k, a, b) }} }}; let e = loan_read({g.j[0]}) {{ |r| read(element(array_span(r), usize({g.j[1]}))) }}; let q = u8(100) / e; if (z < u8(9)) {{ q }} else {{ z }} }}\n"
    return H+f"fn body(x: u8, k: usize, m: {A}, n: {A}) -> u8 {{\n"+'\n'.join(g.pk)+"\n}\n"+G+"fn main() -> unit { "+m+"unit }\n",bad
def one(a):
    seed,N,tag=a; z=None
    for i in range(4000):
        z=prog(G(seed*10000+i),'rare' if seed%2 else 'legal')
        if z: break
    if not z: return seed,'nogen',0,''
    t,bad=z; p=f"/tmp/ev/r4/w/{tag}{seed}"; open(p+'.nl','w').write(t)
    q=subprocess.run([N,'--check',p+'.nl'],capture_output=True,text=True); d=q.stderr+q.stdout
    if q.returncode:
        code=(d.split('error(')[1].split(')')[0] if 'error(' in d else 'CRASH%d'%q.returncode)+d[d.find('['):d.find(']')+1]
        if 'ARITHMETIC' in code or 'DIVISOR' in code: os.remove(p+'.nl')
        return seed,'reject',bool(bad),code
    if bad: return seed,'UNSOUND',True,str(bad)
    q=subprocess.run([N,p+'.nl'],capture_output=True,text=True)
    if q.returncode: return seed,'c17stop',False,q.stderr.split('[')[-1][:60]
    open(p+'.c','w').write(q.stdout)
    for cc in(['gcc-14','-O1','-fsanitize=undefined,address','-fno-sanitize-recover=all'],['gcc-14','-O2']):
        q=subprocess.run(cc+['-std=c17','-Wall','-Wextra','-Werror','-pedantic',p+'.c','-o',p],capture_output=True,text=True)
        if q.returncode: return seed,'CCFAIL',False,q.stderr[:300]
        q=subprocess.run([p],capture_output=True,text=True)
        if q.returncode: return seed,'WRONG',False,cc[0]+q.stderr[:200]
    for e in('.nl','.c',''): os.remove(p+e)
    return seed,'native',False,''
if __name__=='__main__':
    N,tag,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs('/tmp/ev/r4/w',exist_ok=True)
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,[(s,N,tag) for s in range(a,b)]))
    print(tag,collections.Counter((r[1],'illegal' if r[2] else 'legal') for r in R))
    for l in(0,1): print(['legal','illegal'][l],collections.Counter(r[3] for r in R if r[1]=='reject' and r[2]==bool(l)).most_common(9))
    for r in [r for r in R if r[1] in('UNSOUND','CCFAIL','WRONG','c17stop')][:12]: print(r)
    print('odd',[r for r in R if r[1]=='reject' and 'ARITH' not in r[3] and 'DIVISOR' not in r[3]][:12])
