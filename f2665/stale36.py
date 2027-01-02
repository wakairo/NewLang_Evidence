"""「更新の前の事実を、更新の後も使う」誤り（#2703）の表。事実の対象 × 事実の知り方 × 知った所 × 替え方 × 替えた所 × 替えた値 × 後で使う物。
正解は、入力 c,e と始めの数 x、替える数 y の組を全部まねて付ける。assert で止まる道は悪くない。番号が4以上になれば悪。
usage: stale36.py [-nN] 基準 候補…｜show 番号｜固定　　KIND=bool、KIND=Option で場所の中身を替える"""
import sys,re,subprocess,collections,itertools,hashlib,os
from concurrent.futures import ThreadPoolExecutor
CELL=['変数','積の欄','配列の要素','根の欄','linkの先の欄','ref']
FACT=['assert','if','写しの assert','関係','書いた数']
WHERE=['まっすぐ','両方の腕','片腕、他は出る','くり返しの中','片腕だけ','match の両腕']
HOW=['その場','関数','途中で出る関数','丸ごと','別名']
WHEN=['無し','後','腕','出る腕','くり返し','match の腕','前']
VAL=['9','y','1']; USE=['今の値','前の写し']
L=[c for c in itertools.product(CELL,FACT,WHERE,HOW,WHEN,VAL,USE) if not(c[4]=='無し' and(c[3]!='その場' or c[5]!='9')) and not(c[3]=='別名' and c[0] not in('根の欄','linkの先の欄','積の欄')) and not(c[3]=='丸ごと' and c[0]=='ref')]
KIND=os.environ.get('KIND','数')   # 場所の中身：数、bool、Option。bool と Option は、替える前の変種を信じると、来ないはずの腕の番号9を見落とす
CT={'数':'u8','bool':'bool','Option':'Option<u8>'}[KIND]; cv=lambda a:{'数':a,'bool':f'{a} < u8(4)','Option':f'if ({a} < u8(4)) {{ Option<u8>::Some({a}) }} else {{ Option<u8>::None }}'}[KIND]
LIT=lambda k:{'数':f'u8({k})','bool':'true' if k<4 else 'false','Option':f'Option<u8>::Some(u8({k}))' if k<4 else 'Option<u8>::None'}[KIND]
use=lambda a:{'数':a,'bool':f'if ({a}) {{ u8(0) }} else {{ u8(9) }}','Option':f'match {a} {{ None => {{ u8(9) }}, Some(x8) => {{ u8(0) }}, }}'}[KIND]
if KIND!='数': FACT=['if','書いた数']+(['assert'] if KIND=='bool' else []); L=[c for c in L if c[1] in FACT and not(KIND=='Option' and c[0] in('積の欄','根の欄','linkの先の欄'))]
FT='u8' if KIND=='Option' else CT   # 直和は積の欄に置けない
OP='Option<ptr<N>>'
RD={'変数':'v','積の欄':'p@a','配列の要素':'loan_read(t) { |j| read(element(array_span(j), usize(1))) }','根の欄':'loan_read(d) { |s| let j = ref_from_ptr(read, r, s); read(j@k) }','linkの先の欄':'loan_read(d) { |s| let j = ref_from_ptr(read, q, s); read(j@k) }','ref':'read(rx)'}
def wr(ce,how,z):
    f={'その場':lambda w:f'store({w}, {z})','関数':lambda w:f'put({w}, {z})','途中で出る関数':lambda w:f'may({w}, {z}, e)'}.get(how)
    if how=='丸ごと': return {'変数':f'loan_write(v) {{ |w| let z0 = replace(w, {z}); unit }}; ','積の欄':f'loan_write(p) {{ |w| store(w, P {{ a: {z}, b: {z} }}) }}; ','配列の要素':f'loan_write(t) {{ |w| store(w, Array<{CT},2> {{ {z}, {z} }}) }}; ','根の欄':f'loan_read(d) {{ |s| let w = ref_from_ptr(write, r, s); store(w, N {{ k: {z}, next: {OP}::None }}) }}; ','linkの先の欄':f'loan_read(d) {{ |s| let w = ref_from_ptr(write, q, s); store(w, N {{ k: {z}, next: {OP}::None }}) }}; '}[ce]
    if how=='別名': return {'積の欄':f'loan_write(p) {{ |w| store(w@a, {z}) }}; '}.get(ce) or f'loan_read(d) {{ |s| let l7 = {{ let j = ref_from_ptr(read, {"q" if ce=="根の欄" else "r"}, s); read(j@next) }}; match l7 {{ None => {{ unit }}, Some(h) => {{ let w = ref_from_ptr(write, h, s); store(w@k, {z}) }}, }} }}; '
    return {'変数':f'loan_write(v) {{ |w| {f("w")} }}; ','積の欄':f'loan_write(p@a) {{ |w| {f("w")} }}; ','配列の要素':f'loan_write(t) {{ |j| {f("element(array_span(j), usize(1))")} }}; ','根の欄':f'loan_read(d) {{ |s| let w = ref_from_ptr(write, r, s); {f("w@k")} }}; ','linkの先の欄':f'loan_read(d) {{ |s| let w = ref_from_ptr(write, q, s); {f("w@k")} }}; ','ref':f('rx')+'; '}[ce]
def text(c):
    ce,fa,wh,ho,wn,va,us=c; r=RD[ce]; z={'9':LIT(9),'y':'yc','1':LIT(1)}[va]; U=wr(ce,ho,z)
    def fact(i):
      if fa=='書いた数': return wr(ce,'その場',LIT(2))
      if KIND=='bool': return (f'assert({r}); ' if ce in('変数','積の欄') else f'let a{i} = {r}; assert(a{i}); ') if fa=='assert' else f'if ({r}) {{ unit }} else {{ return u8(0); }}; '
      if KIND=='Option': return f'let a{i} = {r}; match a{i} {{ None => {{ return u8(0); }}, Some(y{i}) => {{ unit }}, }}; '
      return {'assert':f'let a{i} = {r}; assert(a{i} < u8(4)); ' if ce not in('変数','積の欄') else f'assert({r} < u8(4)); ','if':f'if ({r} < u8(4)) {{ unit }} else {{ return u8(0); }}; ','写しの assert':f'let a{i} = {r}; let b{i} = a{i}; assert(b{i} < u8(4)); ','関係':f'let a{i} = {r}; assert(a{i} <= m0); ','書いた数':wr(ce,'その場','u8(2)')}[fa]
    F={'まっすぐ':lambda:fact(1),'両方の腕':lambda:f'if (c) {{ {fact(1)}unit }} else {{ {fact(2)}unit }}; ','片腕、他は出る':lambda:f'if (c) {{ return u8(1); }} else {{ {fact(1)}unit }}; ','くり返しの中':lambda:f'let lf = loop (i = u8(0)) {{ {fact(1)}if (i < u8(1)) {{ continue(i + u8(1)); }} else {{ break unit; }} }}; ','片腕だけ':lambda:f'if (c) {{ {fact(1)}unit }} else {{ unit }}; ','match の両腕':lambda:f'match o {{ None => {{ {fact(1)}unit }}, Some(x1) => {{ {fact(2)}unit }}, }}; '}[wh]()
    G={'無し':'','後':U,'前':U,'腕':f'if (e) {{ {U}unit }} else {{ unit }}; ','出る腕':f'if (e) {{ {U}return u8(0); }} else {{ unit }}; ','くり返し':f'let lg = loop (i = u8(0)) {{ if (i < u8(2)) {{ {U}continue(i + u8(1)); }} else {{ break unit; }} }}; ','match の腕':f'match o2 {{ None => {{ {U}unit }}, Some(x2) => {{ unit }}, }}; '}[wn]
    b=(G if wn=='前' else '')+F+f'let old = {r}; '+('' if wn=='前' else G)+(f'let ix = {use(r)}; ' if us=='今の値' else f'let ix = {use("old")}; ')
    b=f'let xc = {cv("x")}; let yc = {cv("y")}; let v = xc; '+('let p = P { a: x, b: x };' if KIND=='Option' else 'let p = P { a: xc, b: xc };')+f' let t = Array<{CT},2> {{ xc, xc }};'+' let m0 = u8(3); '+b+'let ta = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; loan_read(ta) { |j| read(element(array_span(j), usize(ix))) }'
    E=lambda n:f'let e{n} = loan_exclusive_read(d) {{ |w| destroy({n}, w) }}; deallocate(a{n}, erase_slot<N>(e{n})); '; end=E('r')+E('q')+'finalize_domain(d); '
    opts='if (c) { Option<u8>::None } else { Option<u8>::Some(x) }, if (e) { Option<u8>::None } else { Option<u8>::Some(x) }'.split(', ')
    if ce in('根の欄','linkの先の欄'):  # 根の中身は、入口の中でだけ覚えられる
        b=re.sub(r'return (u8\(\d\));',lambda m:end+f'return {m[1]};',b); i=b.rindex('loan_read(ta)')
        g='loan_read(d) { |s| let w1 = ref_from_ptr(write, r, s); store(w1@next, '+OP+'::Some(q)); let w2 = ref_from_ptr(write, q, s); store(w2@next, '+OP+'::Some(r)) }; '+f'let o = {opts[0]}; let o2 = {opts[1]}; '+b[:i]+'let ans = '+b[i:]+'; '+end+'ans'
    else: g=f'let xv = {cv("x")}; let ans = loan_write(xv) {{ |rx| m(rx, c, e, {opts[0]}, {opts[1]}, x, y) }}; '+end+'ans'
    for i,n in reversed(list(enumerate('rq'))): g=f'match try_allocate_one<N>() {{ None => {{ {"".join(E(m) for m in "rq"[:i])}finalize_domain(d); u8(0) }}, Some(y{n}) => {{ let OneBacking {{ allocation: a{n}, raw: w{n} }} = y{n}; let i{n} = into_slot<N>(w{n}); let {n} = loan_read(d) {{ |s| initialize(i{n}, N {{ k: {"x" if KIND=="Option" else cv("x")}, next: {OP}::None }}, s) }}; {g} }}, }}'
    m='' if ce in('根の欄','linkの先の欄') else f'fn m(rx: ref<write,{CT}>, c: bool, e: bool, o: Option<u8>, o2: Option<u8>, x: u8, y: u8) -> u8 {{ {b} }}\n'
    return f'struct N {{ k: {FT}, next: {OP} }}\nstruct P {{ a: {FT}, b: {FT} }}\nfn put(w: ref<write,{CT}>, z: {CT}) -> unit {{ store(w, z) }}\nfn may(w: ref<write,{CT}>, z: {CT}, e: bool) -> unit {{ if (e) {{ return unit; }} else {{ unit }}; store(w, z) }}\n{m}export(c) fn go(c: bool, e: bool, x: u8, y: u8) -> u8 {{ let d = lifetime_domain(); {g} }}\nfn main() -> unit {{ unit }}\n'
class Out(Exception): pass
def bad(k):
    ce,fa,wh,ho,wn,va,us=k
    for c,e,x,y in itertools.product((0,1),(0,1),(1,9),(1,9)):
        V=[x]
        def fact():
            if fa=='書いた数': V[0]=2
            elif V[0]>3: raise Out
        def upd():
            if ho=='途中で出る関数' and e: return
            V[0]={'9':9,'y':y,'1':1}[va]
        try:
            if wn=='前': upd()
            if wh=='片腕、他は出る' and c: raise Out
            if not(wh=='片腕だけ' and not c): fact()
            old=V[0]
            if wn in('後','くり返し'): upd()
            elif wn in('腕','match の腕') and e: upd()
            elif wn=='出る腕' and e: raise Out
            if (V[0] if us=='今の値' else old)>3: return True
        except Out: pass
    return False
def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1],q.stderr[:200]
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='show': c=L[int(A[1])]; print('//','悪' if bad(c) else '良',*c); print(text(c)); sys.exit()
    if A[0]=='固定':
        h=hashlib.sha256(); b=0
        for c in L: t=bad(c); b+=t; h.update((text(c)+str(int(t))).encode())
        print(len(L),'本、悪',b,'sha256',h.hexdigest()); sys.exit()
    n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1; X=[(i,bad(L[i]),text(L[i])) for i in range(0,len(L),n)]; print(len(L),'本の中の',len(X),'本、悪',sum(x[1] for x in X)); base=None
    for K in A:
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda x:one(K,x[2]),X))
        print(K,dict(collections.Counter(('悪' if x[1] else '良',r[1] or ('受理' if r[0]==0 else '?')) for x,r in zip(X,R)).most_common(14)))
        h=[x[0] for x,r in zip(X,R) if r[0]==0 and x[1]]; print('  !!! 誤受理',len(h),[(i,)+L[i] for i in h[:5]])
        if h: print('   ',[dict(collections.Counter(L[i][j] for i in h)) for j in range(7)])
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[1] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[1] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(r[1],((x[0],)+L[x[0]],r[2])) for x,r in zip(X,R) if r[0] and not x[1]]; print('  断る良の例',ex)
