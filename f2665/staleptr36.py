"""stale36.py の続き：場所に置いた `ptr` の先と書く権利を知った後、別の `ptr` に替える（#2703）。
場所 × 先に1度使うか × 知った所 × 替え方 × 替えた所 × 入る ptr × 使い方。入る ptr：nr（同じ根、読むだけ）、q（別の根、数は9）、r（同じ物）。
使い方：書く（読むだけなら悪）、数を番号にする（q なら悪）、r を終えてから読む（r か nr が残れば悪）、q を終えてから読む。
usage: staleptr36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,re,itertools,collections,hashlib
from stale36 import one,OP
from concurrent.futures import ThreadPoolExecutor
CE=['変数','積の欄','link']; TO=['まっすぐ','両方の腕','使わない']; HO=['その場','関数','途中で出る関数','丸ごと']; WN=['無し','後','腕','出る腕','くり返し','match の腕','前']; IN=['nr','q','r']; US=['書く','数','r を終えて読む','q を終えて読む','関数で書く']
L=[c for c in itertools.product(CE,TO,HO,WN,IN,US) if not(c[3]=='無し' and(c[2]!='その場' or c[4]!='q')) and not(c[0]=='link' and c[2]=='丸ごと') and not(c[0]=='変数' and c[2] in('関数','途中で出る関数'))]   # ref<write,ptr<N>> は仮引数に書けない
ld=lambda t:f'loan_read(d) {{ |s| {t} }}'
def text(c):
    ce,to,ho,wn,iN,us=c; z=iN if ce=='変数' else f'{OP}::Some({iN})'; pt='ptr<N>' if ce=='変数' else OP
    f={'その場':lambda w:f'store({w}, {z})','関数':lambda w:f'put({w}, {z})','途中で出る関数':lambda w:f'may({w}, {z}, e)'}.get(ho)
    if ho=='丸ごと': U={'変数':f'let g9 = loan_write(v) {{ |w| replace(w, {z}) }}; ','積の欄':f'loan_write(p) {{ |w| store(w, H {{ p: {z}, n: u8(1) }}) }}; '}[ce]
    else: U={'変数':lambda:f'loan_write(v) {{ |w| {f("w")} }}; ','積の欄':lambda:f'loan_write(p@p) {{ |w| {f("w")} }}; ','link':lambda:ld(f'let w = ref_from_ptr(write, g, s); {f("w@next")}')+'; '}[ce]()
    at=lambda t,el:{'変数':f'{t("v")}','積の欄':f'{{ let l = p@p; match l {{ None => {{ {el} }}, Some(h) => {{ {t("h")} }}, }} }}','link':f'{{ let l = {ld("let j = ref_from_ptr(read, g, s); read(j@next)")}; match l {{ None => {{ {el} }}, Some(h) => {{ {t("h")} }}, }} }}'}[ce]
    k=lambda x:ld(f'let j = ref_from_ptr(read, {x}, s); read(j@k)'); wr=lambda x:ld(f'let j = ref_from_ptr(write, {x}, s); store(j@k, u8(1))')
    T=f'{{ let y = {at(k,"u8(0)")}; {at(wr,"unit")} }}; '
    F={'まっすぐ':T,'両方の腕':f'if (c) {{ {T}unit }} else {{ {T}unit }}; ','使わない':''}[to]
    E=lambda n:f'let e{n} = loan_exclusive_read(d) {{ |w| destroy({n}, w) }}; deallocate(a{n}, erase_slot<N>(e{n})); '; end=E('r')+E('q')+E('g')+'finalize_domain(d); '
    G={'無し':'','後':U,'前':U,'腕':f'if (e) {{ {U}unit }} else {{ unit }}; ','出る腕':f'if (e) {{ {U}{end}return u8(0); }} else {{ unit }}; ','くり返し':f'let lg = loop (i = u8(0)) {{ if (i < u8(2)) {{ {U}continue(i + u8(1)); }} else {{ break unit; }} }}; ','match の腕':f'match o2 {{ None => {{ {U}unit }}, Some(x2) => {{ unit }}, }}; '}[wn]
    R={'書く':at(wr,'unit')+'; let ix = u8(0); ','関数で書く':at(lambda x:ld(f'pk({x}, s)'),'unit')+'; let ix = u8(0); ','数':f'let ix = {at(k,"u8(0)")}; ','r を終えて読む':E('r')+f'let iy = {at(k,"u8(0)")}; let ix = u8(0); ','q を終えて読む':E('q')+f'let iy = {at(k,"u8(0)")}; let ix = u8(0); '}[us]
    en=end.replace(E('r'),'') if us[0]=='r' else end.replace(E('q'),'') if us[0]=='q' else end
    b=(G if wn=='前' else '')+F+('' if wn=='前' else G)+R+f'let ta = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let ans = loan_read(ta) {{ |j| read(element(array_span(j), usize(ix))) }}; {en}ans'
    b='let nr = '+ld('let j = ref_from_ptr(read, r, s); ptr_from_ref(j)')+f'; let v = r; let p = H {{ p: {OP}::Some(r), n: u8(1) }}; '+ld(f'let w = ref_from_ptr(write, g, s); store(w@next, {OP}::Some(r))')+'; let o2 = if (e) { Option<u8>::None } else { Option<u8>::Some(u8(1)) }; '+b
    for i,n in reversed(list(enumerate('rqg'))): b=f'match try_allocate_one<N>() {{ None => {{ {"".join(E(m) for m in "rqg"[:i])}finalize_domain(d); u8(0) }}, Some(y{n}) => {{ let OneBacking {{ allocation: a{n}, raw: w{n} }} = y{n}; let i{n} = into_slot<N>(w{n}); let {n} = loan_read(d) {{ |s| initialize(i{n}, N {{ k: u8({9 if n=="q" else 1}), next: {OP}::None }}, s) }}; {b} }}, }}'
    PM='' if ce=='変数' else f'fn put(w: ref<write,{pt}>, z: {pt}) -> unit {{ store(w, z) }}\nfn may(w: ref<write,{pt}>, z: {pt}, e: bool) -> unit {{ if (e) {{ return unit; }} else {{ unit }}; store(w, z) }}\n'
    return f'struct N {{ k: u8, next: {OP} }}\nstruct H {{ p: {OP}, n: u8 }}\n{PM}fn pk(t: ptr<N>, s: ref<read,LifetimeDomain>) -> unit {{ let j = ref_from_ptr(write, t, s); store(j@k, u8(1)) }}\nexport(c) fn go(c: bool, e: bool) -> u8 {{ let d = lifetime_domain(); {b} }}\nfn main() -> unit {{ unit }}\n'
def bad(x):
    ce,to,ho,wn,iN,us=x
    for c,e in itertools.product((0,1),(0,1)):
        V='r'; K=dict(r=1,q=9)
        def upd(V): return V if ho=='途中で出る関数' and e else iN
        if wn=='前': V=upd(V)
        if to!='使わない':
            if V=='nr': return True
            K[V]=1
        if wn in('後','くり返し') or wn in('腕','match の腕') and e: V=upd(V)
        elif wn=='出る腕' and e: continue
        if us in('書く','関数で書く') and V=='nr': return True
        if us=='数' and K[V[-1] if V=='q' else 'r']>3: return True
        if us[0]=='r' and V in('r','nr') or us[0]=='q' and V=='q': return True
    return False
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
        if h: print('   ',[dict(collections.Counter(L[i][j] for i in h)) for j in range(6)])
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[1] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[1] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(r[1],((x[0],)+L[x[0]],r[2])) for x,r in zip(X,R) if r[0] and not x[1]]; print('  断る良の例',ex)
        print('  良の受理/断り',[{k:(sum(r[0]==0 for x,r in zip(X,R) if not x[1] and L[x[0]][j]==k),sum(r[0]!=0 for x,r in zip(X,R) if not x[1] and L[x[0]][j]==k)) for k in dict.fromkeys(c[j] for c in L)} for j in range(6)])
