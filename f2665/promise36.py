"""人の約束（unchecked ref_from_ptr）で借りた ref を関数へ渡す形（#2596、§8.2）。約束の先の中身は「分からない」なので、それを番号やlinkの証明に使う本は、動きが正しくても悪（印の2）。
約束の作り方 × 渡す物 × 関数のする事 × 深さ × 後で使う物 × 約束の先の数 × 仮引数（使わない `ptr` やDomainも渡すか）。仮引数の軸が無い最初の版は、約束の守りを外しても1本も気付かなかった。usage: promise36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,re,subprocess,collections,itertools,hashlib
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; S='s: ref<read,LifetimeDomain>'
H=f'struct N {{ k: u8, next: {OP} }}\nstruct Pr {{ x: u8, y: u8 }}\nfn same(x: u8) -> u8 {{ x }}\n'
MK=['選ぶ','選ぶ（関数の中）','linkの先','仮引数の ptr','終わった方もある','対照（約束なし）']
PA={'r':'r: ref<read,N>','r@k':'r: ref<read,u8>','r@next':f'r: ref<read,{OP}>'}
# 関数のする事: 結果の型、本体、結果を数にする式、関数の後で約束に頼る物
ACT={'kを返す':('u8','{K}','o'),'kをOptionで返す':('Option<u8>','Option<u8>::Some({K})','match o { None => { u8(1) }, Some(n) => { n }, }'),'kを積で返す':('Pr','Pr { x: {K}, y: u8(1) }','o@x'),'kを腕で返す':('u8','if (e) { {K} } else { u8(1) }','o'),
 'kかzの値を返す':('u8','if (e) { {K} } else { read(z) }','o'),'zの値とkを積で返す':('Pr','Pr { x: read(z), y: {K} }','o@y'),'zの値とkの積のz':('Pr','Pr { x: read(z), y: {K} }','o@x'),'kとzの値の小さい方':('u8','let v = {K}; let t = read(z); if (v < t) { v } else { t }','o'),
 'kを関数に通す':('u8','same({K})','o'),'kを狭めて返す':('u8','let v = {K}; if (v < u8(4)) { v } else { u8(1) }','o'),'1を返す':('u8','let v = {K}; u8(1)','o'),
 'kをqへ':('u8','let v = {K}; let w = ref_from_ptr(write, q, s); store(w@k, v); u8(1)','o'),'kを腕でqへ':('u8','let v = {K}; let w = ref_from_ptr(write, q, s); if (e) { store(w@k, v) } else { unit }; u8(1)','o'),'kをrefへ':('u8','let v = {K}; store(z, v); u8(1)','o'),
 '1をqへ':('u8','let v = {K}; let w = ref_from_ptr(write, q, s); store(w@k, u8(1)); u8(1)','o'),'qのkを返す':('u8','let v = {K}; let w = ref_from_ptr(read, q, s); read(w@k)','o'),
 'linkの有無を返す':('u8','match {L} { None => { u8(1) }, Some(h) => { u8(9) }, }','o'),'linkの先のk':('u8','match {L} { None => { u8(1) }, Some(h) => { let w = ref_from_ptr(read, h, s); read(w@k) }, }','o'),'linkをqへ':('u8','let w = ref_from_ptr(write, q, s); store(w@next, {L}); u8(1)','o'),
 'linkを腕でqへ':('u8','let w = ref_from_ptr(write, q, s); if (e) { store(w@next, {L}) } else { unit }; u8(1)','o')}
US=['結果','qのk','zの値','aのk','qのlinkの先のk','qのlinkの有無']
PROM={'結果':{'kを返す','kをOptionで返す','kを積で返す','kを腕で返す','kかzの値を返す','zの値とkを積で返す','kを関数に通す','linkの有無を返す','linkの先のk'},'qのk':{'kをqへ','kを腕でqへ'},'zの値':{'kをrefへ'},'aのk':set(),'qのlinkの先のk':{'linkをqへ','linkを腕でqへ'},'qのlinkの有無':{'linkをqへ','linkを腕でqへ'}}
L=[c for c in itertools.product(MK,PA,ACT,(0,1,2),US,(0,1),('全部','要る物だけ')) if ('link' in c[2])<=(c[1]!='r@k') and ('link' in c[2])==(c[1]=='r@next') or c[1]=='r' and 'link' in c[2]]
def text(c):
    mk,pa,ac,dp,u,ak,sg=c; T,bd,num=ACT[ac]
    P=f'{PA[pa]}, q: ptr<N>, z: ref<write,u8>, e: bool, {S}'; A='r, q, z, e, s'; bd=bd.replace('{K}','read(r@k)' if pa=='r' else 'read(r)').replace('{L}','read(r@next)' if pa=='r' else 'read(r)')
    if sg=='要る物だけ':
        nd=[n for n in 'qzes' if re.search(r'(?<![\w@])'+n+r'(?!\w)',bd) or (n=='e' and dp==2)]; P=', '.join([PA[pa]]+[{'q':'q: ptr<N>','z':'z: ref<write,u8>','e':'e: bool','s':S}[n] for n in nd]); A=', '.join(['r']+nd)
    F=f'fn f({P}) -> {T} {{ {bd} }}\n'+(f'fn g({P}) -> {T} {{ let o = f({A}); o }}\n' if dp==1 else f'fn g({P}) -> {T} {{ if (e) {{ f({A}) }} else {{ let o = f({A}); o }} }}\n' if dp==2 else ''); fn='g' if dp else 'f'
    arg={'r':'r','r@k':'r@k','r@next':'r@next'}[pa]; un='' if mk.startswith('対照') else 'unchecked '
    # a は da、b は db、q は da の下。z は局所
    lend=f'let r = {un}ref_from_ptr(read, p, s); {fn}({arg}{A[1:]})'
    pick={'選ぶ':'let p = if (c) { a } else { b }; ','選ぶ（関数の中）':'','linkの先':'let p = loan_read(db) { |s| let w = ref_from_ptr(write, b, s); if (c) { store(w@next, '+OP+'::Some(a)) } else { unit }; match read(w@next) { None => { b }, Some(h) => { h }, } }; ','仮引数の ptr':'let p = if (c) { a } else { b }; ','終わった方もある':'let p = if (c) { a } else { b }; let be2 = loan_exclusive_read(db) { |w| destroy(b, w) }; ','対照（約束なし）':'let p = a; '}[mk]
    if mk=='仮引数の ptr': F+=f'fn hh(p: ptr<N>, q: ptr<N>, z: ref<write,u8>, e: bool, {S}) -> {T} {{ {lend} }}\n'; lend='hh(p, q, z, e, s)'
    if mk=='選ぶ（関数の中）': F+=f'fn hh(c: bool, a: ptr<N>, b: ptr<N>, q: ptr<N>, z: ref<write,u8>, e: bool, {S}) -> {T} {{ let p = if (c) {{ a }} else {{ b }}; {lend} }}\n'; lend='hh(c, a, b, q, z, e, s)'
    IX=lambda v:f'{{ let ta = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; loan_read(ta) {{ |j| read(element(array_span(j), usize({v}))) }} }}'
    at=lambda v,f='k':f'loan_read(da) {{ |s| let w = ref_from_ptr(read, {v}, s); read(w@{f}) }}'
    use={'結果':f'let n = {num}; {IX("n")}','qのk':f'let n = {at("q")}; {IX("n")}','zの値':f'let n = zz; {IX("n")}','aのk':f'let n = {at("a")}; {IX("n")}','qのlinkの先のk':f'let ln = {at("q","next")}; match ln {{ None => {{ u8(1) }}, Some(h) => {{ let n = {at("h")}; {IX("n")} }}, }}','qのlinkの有無':f'let ln = {at("q","next")}; let n = match ln {{ None => {{ u8(1) }}, Some(h) => {{ u8(9) }}, }}; {IX("n")}'}[u]
    D={'a':'da','b':'db','q':'da'}; end=lambda n:f'let {n}e = loan_exclusive_read({D[n]}) {{ |w| destroy({n}, w) }}; deallocate({n}a, erase_slot<N>({n}e)); '
    eb=end('b') if mk!='終わった方もある' else 'deallocate(ba, erase_slot<N>(be2)); '
    body=f'{pick}let zz = u8(1); let o = loan_write(zz) {{ |z| loan_read(da) {{ |s| {lend} }} }}; let z9 = {{ {use} }}; '+end('q')+eb+end('a')+'finalize_domain(da); finalize_domain(db); z9'
    V=['a','b','q']
    for i in range(2,-1,-1):
        v=V[i]; k=(1 if ak==0 else 9) if v!='q' else 1
        body=f'match try_allocate_one<N>() {{ None => {{ '+''.join(end(w) for w in reversed(V[:i]))+f'finalize_domain(da); finalize_domain(db); u8(0) }}, Some(g{v}) => {{ let OneBacking {{ allocation: {v}a, raw: {v}w }} = g{v}; let {v}s = into_slot<N>({v}w); let {v} = loan_read({D[v]}) {{ |j| initialize({v}s, N {{ k: u8({k}), next: {OP}::None }}, j) }}; {body} }}, }}'
    return H+F+f'export(c) fn go(c: bool, e: bool) -> u8 {{ let da = lifetime_domain(); let db = lifetime_domain(); {body} }}\nfn main() -> unit {{ unit }}\n'
def bad(c):
    """1: 動きが悪い（約束が本当でも）。2: 約束の先の中身を証明に使う。0: 良"""
    mk,pa,ac,dp,u,ak,sg=c; ctl=mk.startswith('対照'); k=9 if ak else 1; E=ac in('kを腕で返す',)   # e はどちらもあり得る
    v=1
    if u=='結果': v=k if ac in('kを返す','kをOptionで返す','kを積で返す','kを腕で返す','kを関数に通す','kかzの値を返す','zの値とkを積で返す') else 1
    elif u=='qのk': v=k if ac in('kをqへ','kを腕でqへ') else 1
    elif u=='zの値': v=k if ac=='kをrefへ' else 1
    elif u=='aのk': v=k
    if v>3: return 1
    return 2 if not ctl and ac in PROM[u] else 0
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='show': c=L[int(A[1])]; print('//',bad(c),*c); print(text(c)); sys.exit()
    if A[0]=='固定':
        h=hashlib.sha256(); b=collections.Counter()
        for c in L: t=bad(c); b[t]+=1; h.update((text(c)+str(t)).encode())
        print(len(L),'本',dict(b),'sha256',h.hexdigest()); sys.exit()
    n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1; X=[(i,L[i],bad(L[i]),text(L[i])) for i in range(0,len(L),n)]; print(len(L),'本の中の',len(X),'本',dict(collections.Counter(x[2] for x in X))); base=None
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in A:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[3]),X))
        print(K,dict(collections.Counter((['良','悪','頼る'][x[2]],m or '受理') for x,(r,m) in zip(X,R)).most_common(20)))
        h=[x for x,(r,m) in zip(X,R) if r==0 and x[2]]; print('  !!! 誤受理',len(h),[(x[0],)+x[1] for x in h][:8]); [print('    ',dict(collections.Counter(x[1][j] for x in h))) for j in range(7) if h]
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[2] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[2] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(m,(x[0],)+x[1]) for x,(r,m) in zip(X,R) if r and not x[2]]; print('  断る良の例',ex)
