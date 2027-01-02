"""前提の記録（#2596 段1）を試す乱数。ptr、リンク、Option、struct、ref で根を受け取る関数を作り、重なり、終わった根、別のDomain、
読むだけの権利、自分へのリンクなどを混ぜた呼出しから呼ぶ。正解は本体の検査。   prog(種) が1本。stage35.py の集合 rand:種:本数 で使う。"""
import random
T='struct Node { seal: u8, next: Option<ptr<Node>>, last: Option<ptr<Node>> }\nstruct Rest { d: LifetimeDomain, v: u8 }\n'
OP='Option<ptr<Node>>'; NO=OP+'::None'; SM=lambda x:f'{OP}::Some({x})'
IDX=lambda o,n:f'let t{n} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let j{n} = loan_read(t{n}) {{ |q| read(element(array_span(q), usize({o}))) }}; '
SIG='p: ptr<Node>, q: ptr<Node>, m: %s, h: %s, k: ref<read,Node>, c: bool, d: ref<read,LifetimeDomain>, e: ref<read,LifetimeDomain>, w: ref<write,Node>'%(OP,OP)
UNROLL=False  # くり返しを、同じ結果の1つの写しに替える。証明が足りないだけの断りが、本当に正しいかを見る
class G:
    def __init__(s,r,fns): s.r=r; s.n=0; s.fns=fns
    def new(s): s.n+=1; return s.n
    def body(s,P,left,W,O):
        r=s.r
        if left<=0: return f'{O[-1]} ' if O and r.random()<.5 else 'u8(1) '
        X=r.choice(P); n=s.new(); a=r.random(); dd='e' if r.random()<.15 else 'd'
        if a<.22:
            k=r.choice(('read','write')); return f'let w{n} = ref_from_ptr({k}, {X}, {dd}); let o{n} = read(w{n}@seal); '+s.body(P,left-1,W+([f'w{n}'] if k=='write' else []),O+[f'o{n}'])
        if a<.42: return f'let w{n} = ref_from_ptr(write, {X}, {dd}); store(w{n}@seal, u8({r.choice((1,2,250))})); '+s.body(P,left-1,W+[f'w{n}'],O)
        if a<.50 and W:
            w=r.choice(W); return f'let o{n} = read({w}@seal); '+s.body(P,left-1,W,O+[f'o{n}'])
        if a<.58 and W: w=r.choice(W); return f'store({w}@{r.choice(("next","last"))}, {SM(X)}); '+s.body(P,left-1,W,O)
        if a<.64: return f'let y{n} = if (c) {{ {X} }} else {{ {r.choice(P)} }}; '+s.body(P+[f'y{n}']*2,left-1,W,O)
        if a<.82:
            src=r.choice((f'read(rf{n}@next)',f'read(rf{n}@last)','m','h','read(k@next)','read(k@last)','read(w@next)')); pre='' if src[-1]!=')' or 'k@' in src or 'w@' in src else f'let rf{n} = ref_from_ptr(read, {X}, {dd}); '
            return pre+f'match {src} {{ None => {{ u8(1) }}, Some(z{n}) => {{ '+s.body(P+[f'z{n}']*3,left-1,W,O)+'}, }'
        if a<.88 and s.fns:
            g=r.choice(s.fns); return f'let o{n} = {g}({X}, {r.choice(P)}, {r.choice(("m",NO,SM(r.choice(P))))}, {r.choice(("h","read(k@next)",NO,SM(r.choice(P))))}, k, c, {dd}, {r.choice(("d","e","e"))}, w); '+s.body(P,left-1,W,O+[f'o{n}'])
        if a<.92:
            Y=r.choice(P); w=r.choice(("v, u","u, v","u, u"))
            lp=f'loop (u = {X}, v = {Y}, i = u8(0)) {{ if (i < u8(3)) {{ continue({w}, i + u8(1)); }} else {{ break u; }} }}'
            return f'let y{n} = {(Y if w=="v, u" else X) if UNROLL else lp}; '+s.body(P+[f'y{n}']*2,left-1,W,O)
        if O: return IDX(r.choice(O),n)+s.body(P,left-1,W,O)
        return s.body(P,left-1,W,O)
def fn(r,name,fns,left):
    return f'fn {name}({SIG}) -> u8 {{ '+G(r,fns).body(['p','q'],left,['w'],[])+'}\n'
def prog(seed):
    r=random.Random(seed); D=T; fns=[]
    for i in range(r.choice((1,1,2,3))): D+=fn(r,f'f{i}',list(fns),r.randint(2,6)); fns.append(f'f{i}')
    f=fns[-1]; ends=r.random()<.3
    if ends:
        al=lambda:r.choice('pqs')
        call=lambda n:f'let v{n} = loan_read(d) {{ |sx| loan_read(t) {{ |k| loan_write(t9) {{ |w9| {r.choice(fns)}({al()}, {al()}, {r.choice((NO,SM(al())))}, {SM(al())}, k, c, sx, sx, w9) }} }} }}; '
        D+=f'fn fin(p: ptr<Node>, a: Allocation, q: ptr<Node>, s: ptr<Node>, c: bool, d: LifetimeDomain) -> Rest {{ let t9 = Node {{ seal: u8(9), next: '+NO+', last: '+NO+f' }}; let t = Node {{ seal: u8(1), next: {SM(al())}, last: {SM(al())} }}; '+(call(1) if r.random()<.5 else '')+'let e = loan_exclusive_read(d) { |x| destroy(p, x) }; let w = erase_slot<Node>(e); deallocate(a, w); '+(call(2).replace('(p,','(q,') if r.random()<.6 else '')+'Rest { d: d, v: u8(1) } }\n'
    N=['x','y','z']; other=r.choice(N+[None]*6) ; A=lambda:r.choice(N)+'r'
    link=lambda have:SM(r.choice(have)) if have and r.random()<.5 else NO
    FIN=lambda n,D='d1',k='':f'let e{n}{k} = loan_exclusive_read({D}) {{ |x| destroy({n}r, x) }}; let b{n}{k} = erase_slot<Node>(e{n}{k}); deallocate({n}o, b{n}{k}); '
    dom=lambda n:'d2' if n==other else 'd1'
    B='let d1 = lifetime_domain(); let d2 = lifetime_domain(); '; have=[]; tail=''
    for i,n in enumerate(N):
        clean=''.join(FIN(x,dom(x),f'{i}') for x in N[:i])+'finalize_domain(d1); finalize_domain(d2); '
        B+=f'match try_allocate_one<Node>() {{ None => {{ {clean}u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<Node>({n}w); let {n}r = loan_read({dom(n)}) {{ |s| initialize({n}p, Node {{ seal: u8({i+1}), next: {link(have)}, last: {link(have)} }}, s) }}; '
        have.append(n+'r'); tail+='}, } '
    for _ in range(r.randint(0,3)):
        n=r.choice(N); B+=f'loan_read({dom(n)}) {{ |s| let w = ref_from_ptr(write, {n}r, s); store(w@{r.choice(("next","last"))}, {link(have)}) }}; '
    dead=r.choice(N+[None]*5)
    if dead: B+=FIN(dead,dom(dead),'q')
    ro=r.random()<.2; arg=lambda:('ro' if ro and r.random()<.4 else A())
    rn=r.choice([n for n in N if n!=dead])
    if ro: B+=f'let ro = loan_read({dom(rn)}) {{ |s| let q = ref_from_ptr(read, {rn}r, s); ptr_from_ref(q) }}; '
    B+=f'let tw = Node {{ seal: u8(1), next: {SM(arg())}, last: {r.choice((NO,SM(arg())))} }}; '
    live=[n for n in N if n!=dead]
    if ends and dom(live[0])=='d1':
        v=live.pop(0); B+=f'let rest = fin({v}r, {v}o, {arg()}, {arg()}, c, d1); let Rest {{ d: dn, v: o }} = rest; '; B9=''.join(FIN(x,'dn' if dom(x)=='d1' else 'd2','l') for x in live)+'finalize_domain(dn); finalize_domain(d2); '
    else:
        kk=(arg(),arg(),r.choice((NO,SM(arg()),SM(arg()),f'if (c) {{ {SM(arg())} }} else {{ {NO} }}')),r.choice((NO,SM(arg()))))
        ww=r.random(); ed=r.choice(('s','s2','s2','s2')); al=r.choice([x for x in N if x!=dead and dom(x)=='d1'] or ['?'])
        if al=='?': ww=0
        B+=f'let t9 = Node {{ seal: u8(9), next: {r.choice((NO,SM(arg())))}, last: {NO} }}; '
        pre,post,wv=('loan_write(t9) { |w9| ','} ','w9') if ww<.6 else (f'let w9 = ref_from_ptr(write, {al}r, s); ','','w9')
        if r.random()<.3 and ww>=.6: k9=f'let k = ref_from_ptr(read, {al}r, s); '; kq=''
        else: k9='loan_read(tw) { |k| '; kq='} '
        B+=f'let o = loan_read(d1) {{ |s| loan_read(d2) {{ |s2| {k9}{pre}{f}({kk[0]}, {kk[1]}, {kk[2]}, {kk[3]}, k, c, s, {ed}, {wv}) {post}{kq}}} }}; '
        B9=''.join(FIN(x,dom(x),'l') for x in live)+'finalize_domain(d1); finalize_domain(d2); '
    return D+f'export(c) fn go(c: bool) -> u8 {{ {B}{B9}o {tail}}}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    import sys; print(prog(int(sys.argv[1])))
