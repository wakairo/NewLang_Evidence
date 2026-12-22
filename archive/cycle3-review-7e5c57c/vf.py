"""Random programs carrying integer ranges. Each statement is emitted as Pank and as Python.
Python runs every x (all 256, or 0..40 and large for usize), some y, both c. usage: vf.py COMPILER TAG FROM TO"""
import random,subprocess,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
LIM={'u8':(0,255),'i8':(-128,127),'usize':(0,2**64-1),'i32':(-2**31,2**31-1)}
class Bad(Exception): pass
def ops(T):
    lo,hi=LIM[T]
    def ck(v):
        if not lo<=v<=hi: raise Bad('range')
        return v
    def div(a,b):
        if b==0: raise Bad('zero')
        q=abs(a)//abs(b); return ck(q if (a<0)==(b<0) else -q)
    def rem(a,b):
        if b==0: raise Bad('zero')
        r=abs(a)%abs(b); return -r if a<0 else r
    def idx(a):
        if not 0<=a<4: raise Bad('index')
        return a+1
    return ck,div,rem,idx
class G:
    def __init__(s,seed):
        s.r=r=random.Random(seed); s.T=r.choice(['u8','u8','i8','usize','i32']); s.n=0; s.v=['x','y']; s.P=[]; s.S=[]
        s.pk=[]; s.py=[]; s.d=1; s.budget=r.randrange(4,11); s.noloan=s.T in('i8','i32')
        s.stmts(s.budget); a=s.use(); s.o(f"{a}",f"return {a}",semi=False)
    def fresh(s,p='v'): s.n+=1; return f"{p}{s.n}"
    def o(s,k,p,semi=True): s.pk.append('  '*s.d+k+(';' if semi else '')); s.py.append('  '*s.d+p)
    def k(s):
        if s.T in('i8','i32') : return s.r.choice([-3,-1,0,1,2,3,5,9,20,100,127,-128])
        return s.r.choice([0,1,2,3,3,4,5,9,9,20,100,200,250,255] if s.T=='u8' else [0,1,2,3,3,4,5,9,20])
    def L(s,k): return f"{s.T}({k})"
    def var(s): return s.r.choice(s.v[-4:]+['x'])
    def cmp(s):
        op=s.r.choice(['<','<','<','>','==','<=']); a=s.var(); 
        if s.r.random()<.12: b=s.var(); return f"{a} {op} {b}",f"{a} {op} {b}"
        k=s.k(); return f"{a} {op} {s.L(k)}",f"{a} {op} {k}"
    def atom(s):
        if s.r.random()<.45: k=s.k(); return s.L(k),str(k)
        a=s.var(); return a,a
    def arith(s):
        a=s.var(); q=s.r.random(); b=s.atom() if s.r.random()<.3 else (lambda k:(s.L(k),str(k)))(s.r.choice([1,1,2,3]))
        if q<.45: return f"{a} + {b[0]}",f"ck({a}+{b[1]})"
        if q<.62: return f"{a} - {b[0]}",f"ck({a}-{b[1]})"
        if q<.72: return f"{a} * {b[0]}",f"ck({a}*{b[1]})"
        c=s.r.choice([9,16,100])
        if q<.88: return f"{s.L(c)} / {a}",f"div({c},{a})"
        return f"{s.L(c)} % {a}",f"rem({c},{a})"
    def expr(s):
        q=s.r.random()
        if q<.6: return s.atom()
        return s.arith()
    def arm(s): # block value with optional let
        if s.r.random()<.25:
            e=s.arith(); t=s.fresh('t'); return f"{{ let {t} = {e[0]}; {t} }}",e[1]
        e=s.expr(); return f"{{ {e[0]} }}",e[1]
    def let(s,k,p):
        v=s.fresh(); s.o(f"let {v} = {k}",f"{v} = {p}"); s.v.append(v)
    def stmts(s,m):
        for _ in range(m):
            q=s.r.random()
            if q<.12: s.let(*s.arith())
            elif q<.34:
                c=s.cmp(); a=s.arm(); b=s.arm()
                if s.r.random()<.2: k=s.k(); s.o(f"let {s.fresh()} = if ({c[0]}) {a[0]} else {{ return {s.L(k)}; }}",f"if not({c[1]}): return {k}"); v=f"v{s.n}"; s.py.append('  '*s.d+f"{v} = {a[1]}"); s.v.append(v)
                else: s.let(f"if ({c[0]}) {a[0]} else {b[0]}",f"({a[1]}) if ({c[1]}) else ({b[1]})")
            elif q<.42: a=s.arm(); b=s.arm(); s.let(f"match u {{ C => {a[0]}, D => {b[0]}, }}",f"({a[1]}) if c else ({b[1]})")
            elif q<.52:
                a=s.atom(); b=s.atom(); p=s.fresh('p'); s.o(f"let {p} = P {{ a: {a[0]}, b: {b[0]} }}",f"{p} = [{a[1]},{b[1]}]"); s.P.append(p)
            elif q<.60 and s.P:
                p=s.r.choice(s.P); f=s.r.choice('ab'); s.let(f"{p}@{f}",f"{p}[{'ab'.index(f)}]")
            elif q<.63 and s.P:
                p=s.r.choice(s.P); r=s.fresh('p'); c=s.cmp(); p2=s.r.choice(s.P); s.o(f"let {r} = if ({c[0]}) {{ {p} }} else {{ {p2} }}",f"{r} = list({p} if ({c[1]}) else {p2})"); s.P.append(r)
            elif q<.67 and s.P:
                p=s.r.choice(s.P); f=s.r.choice('ab'); a=s.atom(); s.o(f"loan_write({p}@{f}) {{ |r| store(r, {a[0]}) }}",f"{p}[{'ab'.index(f)}] = {a[1]}")
            elif q<.72:
                a=s.atom(); z=s.fresh('s'); c=s.cmp(); b=s.atom()
                if s.r.random()<.5: s.o(f"let {z} = S::B({a[0]})",f"{z} = {a[1]}")
                else: s.o(f"let {z} = if ({c[0]}) {{ S::B({a[0]}) }} else {{ {s.r.choice(['S::A','S::B('+b[0]+')'])} }}",'') ; 
                if not s.py[-1].strip():
                    alt='None' if s.pk[-1].rstrip(';').endswith('S::A }') else b[1]; s.py[-1]='  '*s.d+f"{z} = ({a[1]}) if ({c[1]}) else {alt}"
                k=s.k(); w=s.fresh('w'); s.let(f"match {z} {{ A => {{ {s.L(k)} }}, B({w}) => {{ {w} }}, }}",f"{k} if {z} is None else {z}")
            elif q<.80: h=s.r.choice(['id','cl','cz','ad']); a=s.var(); s.let(f"{h}({a})",f"{h}({a})")
            elif q<.88:
                v=s.r.choice(s.v[2:] or ['']); 
                if not v: continue
                c=s.cmp(); a=s.atom(); w=s.r.choice([f"loan_write({v}) {{ |r| store(r, {a[0]}) }}",f"loan_write({v}) {{ |r| put(r, {a[0]}) }}"])
                if s.r.random()<.3: s.o(w,f"{v} = {a[1]}")
                elif s.r.random()<.6: s.o(f"if ({c[0]}) {{ {w} }} else {{ unit }}",f"if {c[1]}: {v} = {a[1]}")
                else: b=s.atom(); s.o(f"if ({c[0]}) {{ {w} }} else {{ loan_write({v}) {{ |r| store(r, {b[0]}) }} }}",f"{v} = ({a[1]}) if ({c[1]}) else ({b[1]})")
            elif q<.92: v=s.var(); s.let(f"loan_read({v}) {{ |r| {s.r.choice(['read(r)','get(r)'])} }}",v)
            elif q<.95:
                v=s.var(); w=s.fresh('w'); k=s.r.choice([1,2]); s.let(f"loop (i = usize(0), {w} = {v}) {{ if (i < usize(2)) {{ continue(i + usize(1), {s.L(k)}); }} else {{ break {w}; }} }}",str(k))
            elif s.d<4:
                c=s.cmp(); sv=(s.v[:],s.P[:]); 
                s.pk.append('  '*s.d+f"if ({c[0]}) {{"); s.py.append('  '*s.d+f"if {c[1]}:"); s.d+=1; s.stmts(s.r.randrange(1,4))
                a=s.use(); 
                if s.r.random()<.7: s.o(f"return {a}",f"return {a}"); 
                else: s.o("unit","pass",semi=False)
                s.d-=1; s.pk.append('  '*s.d+"} else { unit };"); s.v,s.P=sv
    def use(s):
        e=s.arith(); 
        if s.T=='usize' and s.r.random()<.5:
            a=s.var(); e=(f"loan_read(xs) {{ |q| read(element(array_span(q), {a})) }}",f"idx({a})")
        v=s.fresh('z'); s.o(f"let {v} = {e[0]}",f"{v} = {e[1]}"); return v
def prog(g,quick=None):
    T=g.T; L=lambda k:f"{T}({k})"
    H=f"struct P {{ a: {T}, b: {T} }}\nsum S {{ A, B({T}) }}\nsum U {{ C, D }}\n"
    H+=f"fn id(v: {T}) -> {T} {{ v }}\nfn cl(v: {T}) -> {T} {{ if (v < {L(9)}) {{ v }} else {{ {L(9)} }} }}\nfn cz(v: {T}) -> {T} {{ if (v == {L(0)}) {{ {L(1)} }} else {{ v }} }}\nfn ad(v: {T}) -> {T} {{ if (v < {L(9)}) {{ v + {L(1)} }} else {{ {L(3)} }} }}\n"
    H+=f"fn put(r: ref<write,{T}>, v: {T}) -> unit {{ store(r, v) }}\nfn get(r: ref<read,{T}>) -> {T} {{ read(r) }}\n"
    xs="  let xs = Array<usize,4>{usize(1),usize(2),usize(3),usize(4)};\n" if T=='usize' else ''
    f=H+f"fn f(x: {T}, y: {T}, u: U) -> {T} {{\n{xs}"+'\n'.join(g.pk)+"\n}\n"
    ck,div,rem,idx=ops(T); ns=dict(ck=ck,div=div,rem=rem,idx=idx,id=lambda v:v,cl=lambda v:min(v,9),cz=lambda v:v or 1,ad=lambda v:v+1 if v<9 else 3)
    exec("def f(x,y,c):\n"+'\n'.join(g.py),ns); F=ns['f']; lo,hi=LIM[T]
    X=range(lo,hi+1) if hi-lo<300 else sorted({q for q in list(range(max(lo,-140),270))+[lo,lo+1,hi,hi-1,hi//2] if lo<=q<=hi})
    Y=[q for q in (0,1,2,3,5,9,10,21,101,lo,hi,-1,-3) if lo<=q<=hi]
    bad=set(); nb=0; tot=len(X)*len(Y)*2
    for x in (X if quick is None else sorted(X,key=lambda q:(q*37)%101)):
        for y in Y:
            for c in(1,0):
                try: F(x,y,c)
                except Bad as e:
                    bad.add(str(e)); nb+=1
                    if quick=='legal' or quick=='rare' and nb>tot*.03: return None
    if quick=='rare' and not bad: return None
    if quick=='legal' and g.pk and sum('if' in l or 'loan' in l or 'P {' in l or 'match' in l for l in g.pk)<2: return None
    m=''
    if not bad:
        for j in range(7):
            x,y,c=g.r.choice(list(X)),g.r.choice(Y),g.r.randrange(2)
            if j==0: x=lo
            if j==1: x=hi
            if j==2: x=9
            m+=f"let r{j} = f({L(x)}, {L(y)}, U::{'C' if c else 'D'}); assert(r{j} == {L(F(x,y,c))}); "
    return f+f"fn main() -> unit {{ {m}unit }}\n",bad
def one(a):
    seed,N,tag=a
    want='rare' if seed%4==3 else 'legal'; z=None
    for i in range(3000):
        z=prog(G(seed*10000+i),want)
        if z: break
    if not z: return seed,'nogen',False,''
    t,bad=z; p=f"/tmp/ev/v/{tag}{seed}"; open(p+'.nl','w').write(t)
    q=subprocess.run([N,'--check',p+'.nl'],capture_output=True,text=True); d=q.stderr+q.stdout
    if q.returncode:
        code=(d.split('error(')[1].split(')')[0] if 'error(' in d else 'CRASH%d'%q.returncode)+d[d.find('['):d.find(']')+1]; os.remove(p+'.nl'); return seed,'reject',bool(bad),code
    if bad: return seed,'UNSOUND',True,str(bad)
    q=subprocess.run([N,p+'.nl'],capture_output=True,text=True)
    if q.returncode: os.remove(p+'.nl'); return seed,'c17stop',False,q.stderr.split('[')[-1][:60]
    open(p+'.c','w').write(q.stdout)
    q=subprocess.run(['gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic','-O1','-fsanitize=undefined','-fno-sanitize-recover=all',p+'.c','-o',p],capture_output=True,text=True)
    if q.returncode: return seed,'CCFAIL',False,q.stderr[:200]
    q=subprocess.run([p],capture_output=True,text=True)
    if q.returncode: return seed,'WRONG',False,q.stderr[:200]
    for e in('.nl','.c',''): os.remove(p+e)
    return seed,'native',False,''
if __name__=='__main__':
    N,tag,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,[(s,N,tag) for s in range(a,b)]))
    print(tag,collections.Counter((r[1],'illegal' if r[2] else 'legal') for r in R))
    for l in(0,1): print(' legal' if not l else ' illegal',collections.Counter(r[3] for r in R if r[1]=='reject' and r[2]==bool(l)).most_common(8))
    for r in R:
        if r[1] in('UNSOUND','CCFAIL','WRONG','c17stop'): print(r)
