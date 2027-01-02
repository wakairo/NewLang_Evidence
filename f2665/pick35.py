"""段3の直した版（#2596）：関数の中で2つの ptr から1つを選び、それを要約で決まる関数に渡す。呼んだ側は、選ばれたかもしれない根の古い値を添字に使う（悪）か、読み直さない無関係の根を使う（良）。
選ぶ道：if、match、直和の腕、関数の return、早い return、くり返しの break、Option に入れて出す、2段。usage: pick35.py newlangc…"""
import sys,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; NO=OP+'::None'; SM=lambda x:f'{OP}::Some({x})'; D='ref<read,LifetimeDomain>'
T=f'struct N {{ k: u8, next: {OP} }}\nsum E {{ L(ptr<N>), R(ptr<N>) }}\nsum B {{ X, Y }}\n'
W=f'fn wr(p: ptr<N>, d: {D}) -> u8 {{ let w = ref_from_ptr(write, p, d); store(w@k, u8(250)); u8(1) }}\n'
RT='ptr<N>'
S={ # 名前: (補助の関数, f の中で y を作る文)
 'if':('','let y = if (c) { p } else { q }; '),
 'if 逆':('','let y = if (c) { q } else { p }; '),
 'match':('','let b = if (c) { B::X } else { B::Y }; let y = match b { X => { p }, Y => { q }, }; '),
 '関数 if':(f'fn s(p: {RT}, q: {RT}, c: bool) -> {RT} {{ if (c) {{ p }} else {{ q }} }}\n','let y = s(p, q, c); '),
 '関数 早いreturn':(f'fn s(p: {RT}, q: {RT}, c: bool) -> {RT} {{ if (c) {{ return p; }} else {{ unit }}; q }}\n','let y = s(p, q, c); '),
 '関数 2段':(f'fn s1(p: {RT}, q: {RT}, c: bool) -> {RT} {{ if (c) {{ p }} else {{ q }} }}\nfn s(p: {RT}, q: {RT}, c: bool) -> {RT} {{ s1(q, p, c) }}\n','let y = s(p, q, c); '),
 '関数 Option を受ける':(f'fn s(m: {OP}, q: {RT}) -> {RT} {{ match m {{ None => {{ q }}, Some(z) => {{ z }}, }} }}\n',f'let m = if (c) {{ {SM("p")} }} else {{ {NO} }}; let y = s(m, q); '),
 '関数 札を受ける':(f'fn s(b: B, p: {RT}, q: {RT}) -> {RT} {{ match b {{ X => {{ p }}, Y => {{ q }}, }} }}\n','let b = if (c) { B::X } else { B::Y }; let y = s(b, p, q); '),
 '関数 札で書く':(f'fn s(b: B, p: {RT}, q: {RT}, d: {D}) -> u8 {{ match b {{ X => {{ wr(p, d) }}, Y => {{ wr(q, d) }}, }} }}\n','let b = if (c) { B::X } else { B::Y }; let o0 = s(b, p, q, d); let y = p; '),
 '直和に入れて出す':('','let e = if (c) { E::L(p) } else { E::R(q) }; let y = match e { L(z) => { z }, R(z) => { z }, }; '),
 'Option に入れて出す':('',f'let e = if (c) {{ {SM("p")} }} else {{ {SM("q")} }}; let y = match e {{ None => {{ p }}, Some(z) => {{ z }}, }}; '),
 'くり返しの break':('','let y = loop (i = u8(0)) { if (c) { break p; } else { break q; } }; '),
 'くり返しで入れ替える':('','let y = loop (a = p, b = q, i = u8(0)) { if (i < u8(1)) { continue(b, a, i + u8(1)); } else { break a; } }; '),
}
AFT={'書く':('wr(y, d)',1),'見てから書く':('{ let r = ref_from_ptr(read, p, d); let r2 = ref_from_ptr(read, q, d); wr(y, d) }',1),'書いてから見る':('{ let o = wr(y, d); let r = ref_from_ptr(read, q, d); read(r@k) }',1),'中の添字':('{ let r = ref_from_ptr(read, q, d); let o = read(r@k); if (o < u8(4)) { let z = wr(y, d); let v = read(r@k); let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; loan_read(t) { |zz| read(element(array_span(zz), usize(v))) } } else { u8(0) } }',0)}
FIN=lambda n:f'let e{n} = loan_exclusive_read(d1) {{ |x| destroy({n}r, x) }}; deallocate({n}o, erase_slot<N>(e{n})); '
L=[]
for sn,(pre,y) in S.items():
    for an,(e,lo) in AFT.items():
        for who in(['x','y','z'] if lo else ['-']):
            f=T+W+pre+f'fn f(p: ptr<N>, q: ptr<N>, d: {D}, c: bool) -> u8 {{ {y}{e} }}\n'
            b='let d1 = lifetime_domain(); '; t=''
            for i,n in enumerate('xyz'):
                b+=f'match try_allocate_one<N>() {{ None => {{ {"".join(FIN(x) for x in "xyz"[:i])}finalize_domain(d1); u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = g{n}; let {n}p = into_slot<N>({n}w); let {n}r = loan_read(d1) {{ |s| initialize({n}p, N {{ k: u8({i+1}), next: {NO} }}, s) }}; '; t+='}, } '
            b+='let o = loan_read(d1) { |s| f(xr, yr, s, c) }; '
            if lo: b+=f'let v = loan_read(d1) {{ |s| let r = ref_from_ptr(read, {who}r, s); read(r@k) }}; let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let j = loan_read(t) {{ |zz| read(element(array_span(zz), usize(v))) }}; '
            sure= who=='z'
            bad=not sure and sn+an!='関数 札で書く中の添字' and not (sn=='くり返しで入れ替える' and who=='x')
            p=f+f'export(c) fn go(c: bool) -> u8 {{ {b}{FIN("x")+FIN("y")+FIN("z")}finalize_domain(d1); o {t}}}\nfn main() -> unit {{ unit }}\n'
            L.append(('悪' if bad else '良',sn,an+' '+who,p,''))
if __name__=='__main__':
    for K in sys.argv[1:]:
        def one(x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[3],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return x,q.returncode,m and m[1],q.stderr[:160]
        with ThreadPoolExecutor(4) as e: Z=list(e.map(one,L))
        print(K,len(L),dict(collections.Counter((x[0],'受理' if not r else m) for x,r,m,_ in Z)))
        for x,r,m,s in Z:
            if (x[0]=='悪')==(r==0): print('  ','!!!' if x[0]=='悪' else '   ',*x[:3],m,s[11:] if x[0]=='良' else '')
