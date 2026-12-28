"""PR 2619 の印（parted）の付け漏れ：道によって違うptr、持ち主、直和の種類を、if、match、くり返し、return、関数の中で選ぶ乱数。
python3 partfuzz.py 基準 候補 種 本数。合否か診断が違う物に !!!"""
import sys,subprocess,random,collections
from concurrent.futures import ProcessPoolExecutor
D='struct P { x: usize, y: usize }\nstruct O { d: LifetimeDomain, n: usize }\n'
R=lambda p,z,s='s':f'let {z} = read({{ let r = ref_from_ptr(read, {p}, {s}); r@x }});'
def pick(r,a,b,T='ptr<P>'):
    """(関数か式)。a か b を道で選ぶ"""
    k=r.randrange(7)
    return [f'if (c) {{ {a} }} else {{ {b} }}',f'match o {{ None => {{ {a} }}, Some(t) => {{ {b} }}, }}',f'if (n > usize(3)) {{ if (c) {{ {a} }} else {{ {b} }} }} else {{ {a} }}',
     f'loop (i = usize(0)) {{ if (i == n) {{ break {a}; }} else {{ unit }}; if (i > usize(2)) {{ break {b}; }} else {{ unit }}; continue(i + usize(1)); }}',
     f'loop (i = usize(0), k = {a}) {{ if (i >= usize(2)) {{ break k; }} else {{ unit }}; continue(i + usize(1), {b}); }}',f'{a}',f'{{ let e = if (c) {{ {a} }} else {{ {b} }}; if (n < usize(2)) {{ e }} else {{ {b} }} }}'][k]
def ret(r,a,b):
    return r.choice([f'if (c) {{ return {a}; }} else {{ unit }}; {b}',f'match o {{ None => {{ return {a}; }}, Some(t) => {{ unit }}, }}; {b}',f'loop (i = usize(0)) {{ if (i == n) {{ return {a}; }} else {{ unit }}; if (i > usize(2)) {{ return {b}; }} else {{ unit }}; continue(i + usize(1)); }}',
     f'if (n > usize(1)) {{ if (c) {{ return {a}; }} else {{ return {b}; }} }} else {{ {b} }}',pick(r,a,b)])
NUM=['','let z0 = half(n); let z1 = n - z0; ','let z0 = half(n); let z2 = half(z0); let z1 = n - z2; ','let z0 = half(n); let z1 = z0 - n; ']
def gen(seed):
    r=random.Random(seed); t=D+'fn half(n: usize) -> usize { n / usize(2) }\n'
    A='c: bool, n: usize, o: Option<usize>'
    t+=f'fn p1({A}, a: ptr<P>, b: ptr<P>) -> ptr<P> {{ {r.choice(NUM[:3])}{ret(r,"a","b")} }}\n'
    t+=f'fn p2({A}, a: ptr<P>, b: ptr<P>) -> ptr<P> {{ {r.choice(NUM[:3])}{r.choice(["let q = p1(c, n, o, a, b); q",ret(r,"p1(c, n, o, a, b)","a"),"let q = p1(c, n, o, b, a); "+ret(r,"q","b")])} }}\n'
    t+=f'fn w1({A}, a: ptr<P>, b: ptr<P>) -> Option<ptr<P>> {{ {ret(r,"Option<ptr<P>>::Some(a)",r.choice(["Option<ptr<P>>::Some(b)","Option<ptr<P>>::Some(b)","Option<ptr<P>>::None"]))} }}\n'
    t+=f'fn o1({A}, a: O, b: O) -> O {{ {r.choice(NUM[:3])}'+r.choice(['if (c) { fin(b); a } else { fin(a); b }','if (c) { fin(b); return a; } else { unit }; fin(a); b','fin(b); a','match o { None => { fin(a); b }, Some(t) => { fin(b); a }, }'])+' }\n'
    t+='fn fin(a: O) -> unit { let O { d: d, n: n } = a; finalize_domain(d) }\n'
    def use(r):
        k=r.random(); 
        if k<.35: return f'let q = {r.choice([pick(r,"p","q0"),"p2(c, n, o, p, q0)","p1(c, n, o, p, q0)"])}; let v = loan_read(d) {{ |s| {R("q","v0")} v0 }};'
        if k<.6: return f'let w = {r.choice(["w1(c, n, o, p, q0)",pick(r,"Option<ptr<P>>::Some(p)","Option<ptr<P>>::Some(q0)"),pick(r,"Option<ptr<P>>::Some(p)","Option<ptr<P>>::None")])}; let v = match w {{ Some(q) => {{ loan_read(d) {{ |s| {R("q","v0")} v0 }} }}, None => {{ usize(0) }}, }};'
        if k<.85: return f'let x1 = O {{ d: lifetime_domain(), n: n }}; let x2 = O {{ d: lifetime_domain(), n: usize(1) }}; let y = {r.choice(["o1(c, n, o, x1, x2)","{ let y0 = o1(c, n, o, x1, x2); y0 }","if (c) { fin(x1); x2 } else { fin(x2); x1 }"])}; let v = y@n; fin(y);'
        return 'let v = n;'
    U=use(r); num=r.choice(NUM)+r.choice(['','let z3 = v - half(v); ','let z3 = half(v) - v; ' if r.random()<.3 else ''])
    a,b=r.choice([('',''),('',''),('if (n > usize(1)) { ','}  else { unit }; ')])
    cu=lambda p,a,k:f'let v{k} = loan_exclusive_read(d) {{ |w| destroy({p}, w) }}; deallocate({a}, erase_slot<P>(v{k}));'
    mk=lambda p,a,g,k:f'let OneBacking {{ allocation: {a}, raw: r{k} }} = {g}; let e{k} = into_slot<P>(r{k}); let {p} = loan_read(d) {{ |w| initialize(e{k}, P {{ x: n, y: usize({k}) }}, w) }};'
    dq=r.random(); early=cu('q0','a2',2) if dq<.15 else ''; late='' if early else cu('q0','a2',2)
    t+=f'''export(c) fn go(c: bool, n: usize, m: usize) -> usize {{ let o = if (m > usize(2)) {{ Option<usize>::Some(m) }} else {{ Option<usize>::None }}; let d = lifetime_domain();
  let k = match try_allocate_one<P>() {{ None => {{ usize(0) }}, Some(g1) => {{ {mk("p","a1","g1",1)} let k1 = match try_allocate_one<P>() {{ None => {{ usize(0) }}, Some(g2) => {{ {mk("q0","a2","g2",2)}
    {early} {U} {num} {late} v }}, }}; {cu("p","a1",1)} k1 }}, }}; finalize_domain(d); k }}\n'''
    return t
def ck(K,t):
    q=subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True); return q.returncode, q.stderr.split('\n')[0][11:140]
def one(s): t=gen(s); return s,t,ck(sys.argv[1],t),ck(sys.argv[2],t)
if __name__=='__main__':
    s,n=int(sys.argv[3]),int(sys.argv[4]); c=collections.Counter(); w=collections.Counter(); g=0
    with ProcessPoolExecutor(4) as ex:
        for s,t,a,b in ex.map(one,range(s,s+n),chunksize=10):
            c[('通す' if not a[0] else '断る')+'→'+('通す' if not b[0] else '断る')]+=1; c['診断が違う']+=a!=b; w[a[1].split('[')[-1].split(']')[0]]+=1
            if a!=b and g<3: g+=1; print('!!!',s,a,b); print(t)
    print(dict(c)); print(w.most_common(9))
