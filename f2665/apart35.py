"""段3（#2596）：「2つの名前は別の根」に本当に頼る関数（片方へ大きい値を書いた後、もう片方を前の確かめのまま添字に使う）へ、同じ根を、いろいろな道で渡す。悪は断る、良（別の根）は通る。
usage: apart35.py newlangc…"""
import sys,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; NO=OP+'::None'; SM=lambda x:f'{OP}::Some({x})'; D='ref<read,LifetimeDomain>'
T=f'struct N {{ k: u8, next: {OP} }}\n'
ARR='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; '; IX=lambda o:f'loan_read(t) {{ |zz| read(element(array_span(zz), usize({o}))) }}'
BIG='store(w@k, u8(250)); '; SEE='let o = read(r@k); if (o < u8(4)) { '; END='let s = read(r@k); '+ARR+IX('s')+' } else { u8(0) } '
R=lambda n,p,d='d':f'let {n} = ref_from_ptr(read, {p}, {d}); '; W=lambda n,p,d='d':f'let {n} = ref_from_ptr(write, {p}, {d}); '
SB=f'fn sb(p: ptr<N>, d: {D}) -> unit {{ '+W('w','p')+BIG+'unit }\n'
G={ # 別の根に頼る関数 g(p, q, d)
 '直接':('',R('r','p')+SEE+W('w','q')+BIG+END),
 '書く関数を呼ぶ':(SB,R('r','p')+SEE+'sb(q, d); '+END),
 '先にたどる':('',W('w','q')+R('r','p')+SEE+BIG+END),
 'refを2つ先に':(SB,R('r','p')+R('r2','q')+SEE+'let o2 = read(r2@k); sb(q, d); '+END),
 'リンクの先へ書く':('',R('r','p')+SEE+R('l','q')+'match read(l@next) { None => { u8(0) }, Some(z) => { '+W('w','z')+BIG+END.replace(' } else { u8(0) } ','')+' }, } } else { u8(0) } '),
 '腕の中で書く':('',R('r','p')+SEE+'if (c) { '+W('w','q')+BIG+'unit } else { unit }; '+END),
 'くり返しの中で書く':(SB,R('r','p')+SEE+'let n = loop (i = u8(0)) { if (i < u8(2)) { sb(q, d); continue(i + u8(1)); } else { break i; } }; '+END),
}
def g(nm): pre,b=G[nm]; return T+pre+f'fn g(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ {b}}}\n'
M={ # 間の関数 f と、go での呼び方。(f の定義, 悪の呼び方, 良の呼び方)
 '無し':('','g(xr, xr, s, c)','g(xr, yr, s, c)'),
 '写し':('','g(xr, { let a = xr; a }, s, c)','g(xr, { let a = yr; a }, s, c)'),
 '選ぶ':('','g(xr, if (c) { xr } else { yr }, s, c)','g(xr, if (c) { yr } else { yr }, s, c)'),
 'fが同じ名前を2度':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ g(p, p, d, c) }}\n','f(xr, yr, s, c)',None),
 'fが写しを渡す':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ let a = p; g(p, a, d, c) }}\n','f(xr, yr, s, c)',None),
 'fが選ぶ':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ let a = if (c) {{ p }} else {{ q }}; g(p, a, d, c) }}\n','f(xr, yr, s, c)',None),
 'fがそのまま渡す':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ g(p, q, d, c) }}\n','f(xr, xr, s, c)','f(xr, yr, s, c)'),
 'fが先に見てから渡す':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ '+R('a','p')+'let b = read(a@k); g(p, q, d, c) }\n','f(xr, xr, s, c)','f(xr, yr, s, c)'),
 'fが両方見てから渡す':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ '+R('a','p')+R('a2','q')+'let b = read(a@k); let b2 = read(a2@k); g(p, q, d, c) }\n','f(xr, xr, s, c)','f(xr, yr, s, c)'),
 '3段':(f'fn e(q: ptr<N>, p: ptr<N>, d: {D}, c: bool) -> u8 {{ g(p, q, d, c) }}\nfn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ e(q, p, d, c) }}\n','f(xr, xr, s, c)','f(xr, yr, s, c)'),
 'fがOptionの中を渡す':(f'fn f(p: ptr<N>, m: {OP}, d: {D}, c: bool) -> u8 {{ match m {{ None => {{ u8(0) }}, Some(z) => {{ g(p, z, d, c) }}, }} }}\n',f'f(xr, {SM("xr")}, s, c)',f'f(xr, {SM("yr")}, s, c)'),
 'fがrefの中を渡す':(f'fn f(p: ptr<N>, m: ref<read,{OP}>, d: {D}, c: bool) -> u8 {{ match read(m) {{ None => {{ u8(0) }}, Some(z) => {{ g(p, z, d, c) }}, }} }}\n',f'{{ let v = {SM("xr")}; loan_read(v) {{ |j| f(xr, j, s, c) }} }}',f'{{ let v = {SM("yr")}; loan_read(v) {{ |j| f(xr, j, s, c) }} }}'),
 'fがリンクの先を渡す':(f'fn f(p: ptr<N>, d: {D}, c: bool) -> u8 {{ '+R('a','p')+'match read(a@next) { None => { u8(0) }, Some(z) => { g(p, z, d, c) }, } }\n','SELF f(xr, s, c)','f(yr, s, c)'),
 'fが付けてから先を渡す':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ '+W('a','p')+f'store(a@next, {SM("q")}); match read(a@next) {{ None => {{ u8(0) }}, Some(z) => {{ g(p, z, d, c) }}, }} }}\n','f(xr, xr, s, c)','f(xr, yr, s, c)'),
 '関数で付けてから先を渡す':(f'fn ln(p: ptr<N>, q: ptr<N>, d: {D}) -> unit {{ '+W('a','p')+f'store(a@next, {SM("q")}); unit }}\nfn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ ln(p, q, d); '+R('a','p')+'match read(a@next) { None => { u8(0) }, Some(z) => { g(p, z, d, c) }, } }\n','f(xr, xr, s, c)','f(xr, yr, s, c)'),
 '2つのリンクの先':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ '+R('a','p')+R('b','q')+'match read(a@next) { None => { u8(0) }, Some(y) => { match read(b@next) { None => { u8(0) }, Some(z) => { g(y, z, d, c) }, } }, } }\n','f(yr, zr, s, c)',None),
 'くり返しで渡す':(f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ loop (a = p, b = q, i = u8(0), v = u8(0)) {{ if (i < u8(2)) {{ let t0 = g(a, b, d, c); continue(a, a, i + u8(1), t0); }} else {{ break v; }} }} }}\n','f(xr, yr, s, c)',None),
}
FIN=lambda n:f'let e{n} = loan_exclusive_read(d1) {{ |x| destroy({n}r, x) }}; deallocate({n}o, erase_slot<N>(e{n})); '
def prog(gn,mn,bad):
    f,b,ok=M[mn]; e=b if bad else ok
    if e is None: return
    self_='SELF ' in e; e=e.replace('SELF ',''); b='let d1 = lifetime_domain(); '; t=''
    for i,n in enumerate('xyz'):
        b+=f'match try_allocate_one<N>() {{ None => {{ {"".join(FIN(x) for x in "xyz"[:i])}finalize_domain(d1); u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<N>({n}w); let {n}r = loan_read(d1) {{ |s| initialize({n}p, N {{ k: u8({i+1}), next: {NO if i==0 else SM("xr")} }}, s) }}; '; t+='}, } '
    b+=f'loan_read(d1) {{ |s| {W("w0","xr","s")}store(w0@next, {SM("xr")}) }}; '
    if gn=='リンクの先へ書く': b+=f'loan_read(d1) {{ |s| {W("w1","yr","s")}store(w1@next, {SM("zr")}) }}; '
    if mn=='fがリンクの先を渡す' and gn=='リンクの先へ書く' and not bad: return   # x は自分に付くので、良にならない
    if mn=='2つのリンクの先' and gn=='リンクの先へ書く': return   # z と x になり、悪にならない
    return g(gn)+f+f'export(c) fn go(c: bool) -> u8 {{ {b}let o = loan_read(d1) {{ |s| {e} }}; {FIN("x")+FIN("y")+FIN("z")}finalize_domain(d1); o {t}}}\nfn main() -> unit {{ unit }}\n'
L=[('悪' if bad else '良',gn,mn,p,'') for gn in G for mn in M for bad in(1,0) for p in[prog(gn,mn,bad)] if p]
if __name__=='__main__':
    for K in sys.argv[1:]:
        def one(x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[3],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return x,q.returncode,m and m[1]
        with ThreadPoolExecutor(4) as e: Z=list(e.map(one,L))
        print(K,len(L),dict(collections.Counter((x[0],'受理' if not r else m) for x,r,m in Z)))
        for x,r,m in Z:
            if (x[0]=='悪')==(r==0): print('  ','!!!' if x[0]=='悪' else '   ',x[0],x[1],x[2],m)
