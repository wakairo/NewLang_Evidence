"""要素の `ref` を、数・Option・積・直和を返す関数へ渡す（#2596 の行35、`3ce007f3`）。置き場所×結果の型×関数のする事×渡す要素の組×後で番号に使う物。正解は腕と添字を全部まねて付ける。
usage: elem36.py [-nN] 基準 候補…｜show 番号"""
import sys,re,subprocess,collections,itertools
from concurrent.futures import ThreadPoolExecutor
KT={'u8':('u8','%s','v'),'Option':('Option<u8>','Option<u8>::Some(%s)','match v { None => { u8(0) }, Some(n) => { n }, }'),'積':('Pr','Pr { x: %s, y: u8(1) }','v@x'),'直和':('Su','Su::X(%s)','match v { X(n) => { n }, Y(n) => { n }, }'),'積のOption':('Option<Pr>','Option<Pr>::Some(Pr { x: %s, y: u8(1) })','match v { None => { u8(0) }, Some(n) => { n@x }, }')}
AR='Array<u8,4>{u8(1),u8(1),u8(1),u8(1)}'; ST='Array<St,4>{e0,e0,e0,e0}'; NE='Array<Array<u8,4>,2>{r0,r0}'
PLC=['局所','積の配列の欄','ref の配列','ヒープの配列']
def place(pl,T):   # 前置き、借りて呼ぶ式、読む式、片付け
    AL=f'let a = {AR}; '; S4='; '.join(f'store(element(array_span(b), usize({i})), u8(1))' for i in range(4))
    B=lambda el:f'let er = {el[0]}; let es = {el[1]}; '
    return {'局所':(AL,'loan_write(a) { |z| CALL }','array_span(z)','loan_read(a) { |z| READ }',''),
     '積の配列の欄':(f'let e0 = St {{ k: u8(1), j: u8(1) }}; let a = {ST}; ','loan_write(a) { |z| CALL }','array_span(z)','loan_read(a) { |z| READ }',''),
     'ref の配列':(S4+'; ','{ CALL }','array_span(b)','{ READ }',''),
     'ヒープの配列':(f'let OneBacking {{ allocation, raw }} = gg; let d = lifetime_domain(); let sl = into_slot<Array<u8,4>>(raw); let p = loan_read(d) {{ |j| initialize(sl, {AR}, j) }}; ','loan_read(d) { |j| let z = ref_from_ptr(write, p, j); CALL }','array_span(z)','loan_read(d) { |j| let z = ref_from_ptr(read, p, j); READ }','let e = loan_exclusive_read(d) { |w| destroy(p, w) }; deallocate(allocation, erase_slot<Array<u8,4>>(e)); finalize_domain(d); ')}[pl]
DO={'読むだけ':'let x = read(r);','r に9、前を返す':'let x = replace(r, u8(9));','r に9、後を返す':'store(r, u8(9)); let x = read(r);','s に9、r を返す':'store(s, u8(9)); let x = read(r);','r に2、s に9、r を返す':'store(r, u8(2)); store(s, u8(9)); let x = read(r);','腕で s に9、r を返す':'if (c) { store(s, u8(9)) } else { unit }; let x = read(r);',
 '読んでから s に9':'let x = read(r); store(s, u8(9));','くり返しで s に9':'loop (k = u8(0)) { if (k < u8(2)) { store(s, u8(9)); continue(k + u8(1)); } else { break unit; } }; let x = read(r);','s に9、r に2':'store(s, u8(9)); store(r, u8(2)); let x = read(s);','深い関数で s に9':'let u = g(s); let x = read(r);','腕で先に返す':'if (c) { store(s, u8(9)); return %s; } else { unit }; let x = read(r);'}
PR=[(1,1),(1,2),('i',1),(1,'i'),('i','i')]; US=['結果','1番','2番','i番','結果の後に1番']
L=list(itertools.product(PLC,KT,DO,PR,US,(0,1)))
def text(c):
    pl,ty,do,(r,s),u,deep=c; T,mk,bk=KT[ty]; init,call,sp,rd,fin=place(pl,T); N=lambda z:f'usize({z})' if z!='i' else 'i'; fl='@k' if pl=='積の配列の欄' else ''
    el=lambda z:f'element({sp}, {N(z)})'; D=DO[do]; D=D%(mk%'u8(1)') if '%s' in D else D
    IX=lambda v:f'let t = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; loan_read(t) {{ |j| read(element(array_span(j), usize({v}))) }}'
    A=lambda z:'let y = '+rd.replace('READ',f'let ey = {el(z)}; read(ey{fl})')+'; '+IX('y'); use={'結果':f'let n = {bk}; '+IX('n'),'1番':A(1),'2番':A(2),'i番':A('i'),'結果の後に1番':f'let n = {bk}; let m = if (n < u8(4)) {{ n }} else {{ u8(0) }}; let q = {{ {IX("m")} }}; {A(1)}'}[u]
    fn='h' if deep else 'f'; H=f'fn h(r: ref<write,u8>, s: ref<write,u8>, c: bool) -> {T} {{ let v = f(r, s, c); v }}\n' if deep else ''
    cl=f'let er = {el(r)}; let es = {el(s)}; {fn}(er@k, es@k, c)' if fl else f'{fn}({el(r)}, {el(s)}, c)'
    body=f'{init}let v = {call.replace("CALL",cl)}; let zz = {{ {use} }}; {fin}zz'; body=f'match try_allocate_one<Array<u8,4>>() {{ None => {{ u8(0) }}, Some(gg) => {{ {body} }}, }}' if fin else body
    return f'struct Pr {{ x: u8, y: u8 }}\nstruct St {{ k: u8, j: u8 }}\nsum Su {{ X(u8), Y(u8), }}\nfn g(s: ref<write,u8>) -> Option<u8> {{ store(s, u8(9)); Option<u8>::None }}\nfn f(r: ref<write,u8>, s: ref<write,u8>, c: bool) -> {T} {{ {D} {mk%"x"} }}\n{H}export(c) fn go(c: bool, i: usize, nonnull b: ref<write,Array<u8,4>>) -> u8 {{ if (i < usize(4)) {{ {body} }} else {{ u8(0) }} }}\nfn main() -> unit {{ unit }}\n'
def bad(c):
    pl,ty,do,(r,s),u,deep=c
    for C,i in itertools.product((0,1),range(4)):
        m=[1]*4; R=i if r=='i' else r; S=i if s=='i' else s
        if do=='r に9、前を返す': x=m[R]; m[R]=9
        elif do=='r に9、後を返す': m[R]=9; x=9
        elif do=='読むだけ': x=1
        elif do in('s に9、r を返す','くり返しで s に9','深い関数で s に9'): m[S]=9; x=m[R]
        elif do=='r に2、s に9、r を返す': m[R]=2; m[S]=9; x=m[R]
        elif do=='腕で s に9、r を返す':
            if C: m[S]=9
            x=m[R]
        elif do=='読んでから s に9': x=m[R]; m[S]=9
        elif do=='s に9、r に2': m[S]=9; m[R]=2; x=m[S]
        else:
            x=1
            if C: m[S]=9
            else: x=m[R]
        if {'結果':x,'1番':m[1],'2番':m[2],'i番':m[i],'結果の後に1番':m[1]}[u]>3: return True
    return False
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='show': c=L[int(A[1])]; print('//','悪' if bad(c) else '良',*c); print(text(c)); sys.exit()
    n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1; X=[(i,L[i],bad(L[i]),text(L[i])) for i in range(0,len(L),n)]; print(len(L),'本の中の',len(X),'本、悪',sum(x[2] for x in X)); base=None
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in A:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[3]),X))
        print(K,dict(collections.Counter(('悪' if x[2] else '良',m or '受理') for x,(r,m) in zip(X,R)).most_common(16)))
        h=[x for x,(r,m) in zip(X,R) if r==0 and x[2]]; print('  !!! 誤受理',len(h),[(x[0],)+x[1] for x in h][:6])
        num={(x[1][0],)+x[1][2:]:r for x,(r,m) in zip(X,R) if x[1][1]=='u8'}; d=[x for x,(r,m) in zip(X,R) if num.get((x[1][0],)+x[1][2:],r)!=r]; print('  数を返す時と答えが違う',len(d),[(x[0],)+x[1] for x in d][:4],dict(collections.Counter(x[1][0]+x[1][1] for x in d)))
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[2] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[2] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(m,(x[0],)+x[1]) for x,(r,m) in zip(X,R) if r and not x[2]]; print('  断る良の例',ex)
