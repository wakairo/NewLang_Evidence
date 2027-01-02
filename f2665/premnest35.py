"""呼び先の前提を、呼ぶ側へ運ぶ所（#2596 段2）を試す乱数。2〜5段の関数。下の関数は ptr を読む、書く、リンクをたどる、終える。上の関数は、
順を替えた名前、同じ名前、リンクの先、選んだ物、書き替えた後のリンクを渡す。   prog(種) が1本。stage35.py の集合 nest:種:本数。"""
import random
T='struct Node { seal: u8, next: Option<ptr<Node>>, last: Option<ptr<Node>> }\nstruct Rest { d: LifetimeDomain, v: u8 }\n'
OP='Option<ptr<Node>>'; NO=OP+'::None'; SM=lambda x:f'{OP}::Some({x})'
IDX=lambda o,n:f'let t{n} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let j{n} = loan_read(t{n}) {{ |zz| read(element(array_span(zz), usize({o}))) }}; '
FIN=lambda p,a,n,D:f'let e{n} = loan_exclusive_read({D}) {{ |x| destroy({p}, x) }}; let b{n} = erase_slot<Node>(e{n}); deallocate({a}, b{n}); '
class B:
    def __init__(s,r,fns): s.r=r; s.n=0; s.fns=fns
    def k(s): s.n+=1; return s.n
    # 根を見る関数：p, q, m（リンク）, c, d（ref）
    def see(s,P,left,O,W):
        r=s.r; n=s.k(); a=r.random(); X=r.choice(P)
        if left<=0: return r.choice(O)+' ' if O and r.random()<.6 else 'u8(1) '
        go=lambda P2=P,O2=O,W2=W:s.see(P2,left-1,O2,W2)
        if s.fns and a<.45:
            f=r.choice(s.fns[-3:]); Y=r.choice([x for x in P if x!=X] or P) if r.random()<.85 else X
            return f'let o{n} = {f}({X}, {Y}, {r.choice((NO,SM(r.choice(P)),"m"))}, c, d); '+go(O2=O+[f'o{n}'])
        if a<.58: return f'let r{n} = ref_from_ptr(read, {X}, d); let o{n} = read(r{n}@seal); '+go(O2=O+[f'o{n}'],W2=W+[(f'r{n}',0)])
        if a<.68: return f'let w{n} = ref_from_ptr(write, {X}, d); store(w{n}@seal, u8({r.choice((1,2,250))})); '+go(W2=W+[(f'w{n}',1)])
        if a<.74 and W: return f'let o{n} = read({r.choice(W)[0]}@seal); '+go(O2=O+[f'o{n}'])
        if a<.79 and any(w[1] for w in W): return f'store({r.choice([w[0] for w in W if w[1]])}@{r.choice(("next","last"))}, {r.choice((NO,SM(X)))}); '+go()
        if a<.90:
            src='m' if r.random()<.4 else f'read(rf{n}@{r.choice(("next","last"))})'; pre='' if src=='m' else f'let rf{n} = ref_from_ptr(read, {X}, d); '
            return pre+f'match {src} {{ None => {{ {r.choice(O) if O else "u8(1)"} }}, Some(z{n}) => {{ '+go(P2=P+[f'z{n}']*2)+'}, }'
        if a<.94: return f'if (c) {{ '+s.see(P,left-2,O,W)+'} else { '+s.see(P,left-2,O,W)+'} '
        if a<.97 and O: return IDX(r.choice(O),n)+go()
        return f'let y{n} = {X}; '+go(P2=P+[f'y{n}'])
    # 終える関数：p と a を受け取り、Domain を返す
    def end(s,ends):
        r=s.r; t=''; live=['p','q','s']; D='d'
        def look():
            n=s.k(); f=r.choice(s.fns); X,Y=(r.sample(live,2) if len(live)>1 and r.random()<.9 else [r.choice(live)]*2)
            if r.random()<.12: X='p'
            return f'let v{n} = loan_read({D}) {{ |sx| {f}({X}, {Y}, {r.choice((NO,SM(r.choice(live))))}, c, sx) }}; '
        for _ in range(r.randint(0,2)): t+=look()
        n=s.k()
        if ends and r.random()<.7:
            X,Y=r.sample(['q','s'],2) if r.random()<.9 else ('q','q'); t+=f'let z{n} = {r.choice(ends[-2:])}(p, a, {X}, {Y}, c, {D}); let Rest {{ d: d{n}, v: u{n} }} = z{n}; '; D=f'd{n}'
        else: t+=FIN('p','a',n,D)
        live=['q','s'] if r.random()<.95 else ['p','q','s']
        for _ in range(r.randint(0,2)): t+=look()
        return t+f'Rest {{ d: {D}, v: u8(1) }} '
def prog(seed):
    r=random.Random(seed); D=T; fns=[]; ends=[]
    for i in range(r.randint(2,5)):
        D+=f'fn f{i}(p: ptr<Node>, q: ptr<Node>, m: {OP}, c: bool, d: ref<read,LifetimeDomain>) -> u8 {{ '+B(r,list(fns)).see(['p','q'],r.randint(1,2) if i==0 else r.randint(1,4),[],[])+'}\n'; fns.append(f'f{i}')
    E=r.random()<.45
    if E:
        for i in range(r.randint(1,3)): D+=f'fn g{i}(p: ptr<Node>, a: Allocation, q: ptr<Node>, s: ptr<Node>, c: bool, d: LifetimeDomain) -> Rest {{ '+B(r,list(fns)).end(list(ends))+'}\n'; ends.append(f'g{i}')
    N=['x','y','z']; other=r.choice(N+[None]*11); dom=lambda n:'d2' if n==other else 'd1'; body='let d1 = lifetime_domain(); let d2 = lifetime_domain(); '; have=[]; tail=''
    link=lambda:SM(r.choice(have)) if have and r.random()<.55 else NO
    for i,n in enumerate(N):
        clean=''.join(FIN(x+'r',x+'o',f'{x}{i}',dom(x)) for x in N[:i])+'finalize_domain(d1); finalize_domain(d2); '
        body+=f'match try_allocate_one<Node>() {{ None => {{ {clean}u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<Node>({n}w); let {n}r = loan_read({dom(n)}) {{ |s| initialize({n}p, Node {{ seal: u8({i+1}), next: {link()}, last: {link()} }}, s) }}; '; have.append(n+'r'); tail+='}, } '
    if r.random()<.35:
        n=r.choice(N); body+=f'loan_read({dom(n)}) {{ |s| let w = ref_from_ptr(write, {n}r, s); store(w@{r.choice(("next","last"))}, {link()}) }}; '
    dead=r.choice(N+[None]*9); body+=FIN(dead+'r',dead+'o','q',dom(dead)) if dead else ''
    X=r.sample(N,3) if r.random()<.85 else [r.choice(N) for _ in N]; A=[x+'r' for x in X]
    if r.random()<.1:
        rn=r.choice([n for n in N if n!=dead]); body+=f'let ro = loan_read({dom(rn)}) {{ |s| let q = ref_from_ptr(read, {rn}r, s); ptr_from_ref(q) }}; '; A[r.randrange(3)]='ro'
    live=[n for n in N if n!=dead]; Dn='d1'
    if E and X[0]!=dead and dom(X[0])=='d1':
        body+=f'let rest = {ends[-1]}({A[0]}, {X[0]}o, {A[1]}, {A[2]}, c, d1); let Rest {{ d: dn, v: o }} = rest; '; live.remove(X[0]); Dn='dn'
    else: body+=f'let o = loan_read(d1) {{ |s| {fns[-1]}({A[0]}, {A[1]}, {r.choice((NO,SM(A[2])))}, c, s) }}; '
    body+=''.join(FIN(x+'r',x+'o',x+'l',dom(x).replace('d1',Dn)) for x in live)+f'finalize_domain({Dn}); finalize_domain(d2); '
    return D+f'export(c) fn go(c: bool) -> u8 {{ {body}o {tail}}}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    import sys; print(prog(int(sys.argv[1])))
