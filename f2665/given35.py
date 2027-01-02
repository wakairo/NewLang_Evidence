import sys,itertools
pass
OP='Option<ptr<N>>'; NO=OP+'::None'; SM=lambda x:f'{OP}::Some({x})'; D='ref<read,LifetimeDomain>'
R=lambda n,p:f'let {n} = ref_from_ptr(read, {p}, d); '; W=lambda n,p:f'let {n} = ref_from_ptr(write, {p}, d); '
def mk(go1,mid,see,ini):
    T=f'struct N {{ k: u8, next: {OP}, last: {OP} }}\n'
    A=f'store(w@next, {NO}); '; B=W('v','z')+{'some':f'store(v@last, {SM("p")}); ','none':f'store(v@last, {NO}); ','k':'store(v@k, u8(9)); '}[mid]
    G=f'fn g(p: ptr<N>, d: {D}) -> u8 {{ '+W('w','p')+'match read(w@next) { None => { u8(0) }, Some(z) => { '+(A+B if go1 else B+A)+'u8(1) }, } }\n'
    S={'match':'match read(c0@last) { None => { u8(40) }, Some(y) => { '+R('t','y')+'let m = read(t@k); m } }'.replace('m } }','m }, }'),'k':'read(c0@k)','if':'let m = read(c0@k); if (m == u8(5)) { u8(50) } else { u8(60) }','two':'let a = read(c0@last); match a { None => { u8(41) }, Some(y) => { u8(42) }, }'}[see]
    F=f'fn f(p: ptr<N>, q: ptr<N>, d: {D}) -> u8 {{ '+W('a','q')+f'store(a@last, {ini}); store(a@k, u8(5)); '.replace('INI','')+W('b','p')+f'store(b@next, {SM("q")}); let o = g(p, d); '+S.replace('c0','a')+' }\n'
    FIN=lambda n:f'let e{n} = loan_exclusive_read(d1) {{ |x| destroy({n}r, x) }}; deallocate({n}o, erase_slot<N>(e{n})); '
    b='let d1 = lifetime_domain(); '; t=''
    for i,n in enumerate('xy'):
        b+=f'match try_allocate_one<N>() {{ None => {{ {"".join(FIN(x) for x in "xy"[:i])}finalize_domain(d1); u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<N>({n}w); let {n}r = loan_read(d1) {{ |s| initialize({n}p, N {{ k: u8({i+1}), next: {NO}, last: {NO} }}, s) }}; '; t+='}, } '
    return T+G+F+f'export(c) fn go(c: bool) -> u8 {{ {b}let o = loan_read(d1) {{ |s| f(xr, yr, s) }}; {FIN("x")+FIN("y")}finalize_domain(d1); o {t}}}\nfn main() -> unit {{ unit }}\n'
C=[(a,m,s,i) for a in(0,1) for m in('some','none','k') for s in('match','k','if','two') for i in(NO,SM('p'))]
def prog(i): return mk(*C[i])
