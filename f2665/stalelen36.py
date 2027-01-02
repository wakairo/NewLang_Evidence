"""stale36.py の続き：`HeapArray` の長さを知った後、別の長さの配列と入れ替える（#2703）。後で番号5を読む。
持ち方 × 長さの知り方 × 知った所 × 入れ替え方 × 入れ替えた所 × 入る配列の長さ × 読み方。正解は c,e,m をまねて付ける。
usage: stalelen36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,re,itertools,collections,hashlib
from stale36 import one
from concurrent.futures import ThreadPoolExecutor
HOLD=['変数の積','仮引数のref']; FA=['作った時','assert','写しの assert','隣の数','範囲の中']; WH=['まっすぐ','両方の腕','片腕、他は出る','くり返しの中']
HO=['その場','関数','途中で出る関数','積を渡して返す']; WN=['無し','後','腕','出る腕','くり返し','match の腕','前']; LN=['2','8','m']; RE=['その場']
L=[c for c in itertools.product(HOLD,FA,WH,HO,WN,LN,RE) if not(c[4]=='無し' and(c[3]!='その場' or c[5]!='2')) and not(c[1]=='作った時' and c[2]!='まっすぐ') and not(c[0]=='仮引数のref' and c[3] in('積ごと','積を渡して返す')) and not(c[1]=='範囲の中' and c[2]!='まっすぐ') and not(c[0]=='仮引数のref' and c[1]=='作った時')]
def text(c):
    hd,fa,wh,ho,wn,ln,re_=c; loc=hd=='変数の積'; U={'2':'usize(2)','8':'usize(8)','m':'m'}[ln]
    sp=lambda t:(f'loan_read(b) {{ |j| {t("array_span(j@data)")} }}' if loc else '{ '+t('array_span(wb@data)')+' }')
    n='b@n' if loc else 'read(wb@n)'
    # 入れ替えて、使わない方を返す式
    X=lambda h:{'その場':f'loan_write(b) {{ |w| replace(w@data, {h}) }}' if loc else f'replace(wb@data, {h})','関数':f'loan_write(b) {{ |w| sw(w, {h}) }}' if loc else f'sw(wb, {h})','途中で出る関数':f'loan_write(b) {{ |w| sm(w, {h}, e) }}' if loc else f'sm(wb, {h}, e)','積ごと':f'{{ let Buf {{ data: q1, n: q2 }} = loan_write(b) {{ |w| replace(w, Buf {{ data: {h}, n: usize(8) }}) }}; q1 }}','積を渡して返す':f'{{ let Two {{ b: b1, h: h1 }} = tw(b, {h}); QQ }}'}[ho]
    if ho=='積を渡して返す' and wn!='後': return None
    def ex(i):
        if ho=='積を渡して返す': return f'let Two {{ b: bb, h: o{i} }} = tw(b, h); release_heap(o{i}); '
        return f'let o{i} = {X("h")}; release_heap(o{i}); '
    fin='let Buf { data: z1, n: z2 } = b; release_heap(z1); ' if loc else ''
    def fact(i):
        ln_=sp(lambda a:f'len({a})')
        return {'作った時':'','assert':f'let n{i} = {ln_}; assert(usize(5) < n{i}); ','写しの assert':f'let n{i} = {ln_}; let k{i} = n{i}; assert(k{i} == usize(8)); ','隣の数':f'let n{i} = {ln_}; let k{i} = {n}; assert(k{i} <= n{i}); assert(usize(5) < k{i}); ','範囲の中':'let y0 = '+sp(lambda a:f'let a0 = {a}; assert(usize(5) < len(a0)); read(element(a0, usize(5)))')+'; '}[fa]
    F={'まっすぐ':lambda:fact(1),'両方の腕':lambda:f'if (c) {{ {fact(1)}unit }} else {{ {fact(2)}unit }}; ','片腕、他は出る':lambda:f'if (c) {{ release_heap(h); {fin}return u8(1); }} else {{ {fact(1)}unit }}; ','くり返しの中':lambda:f'let lf = loop (i = u8(0)) {{ {fact(1)}if (i < u8(1)) {{ continue(i + u8(1)); }} else {{ break unit; }} }}; '}[wh]()
    G={'無し':'release_heap(h); ','後':ex(5),'前':ex(5),'腕':f'let o5 = if (e) {{ {X("h")} }} else {{ h }}; release_heap(o5); ','出る腕':f'if (e) {{ {ex(5)}{fin}return u8(0); }} else {{ unit }}; release_heap(h); ','くり返し':f'let o5 = loop (i = u8(0), g = h) {{ if (i < u8(1)) {{ let g2 = {X("g")}; continue(i + u8(1), g2); }} else {{ break g; }} }}; release_heap(o5); ','match の腕':f'let o5 = match o2 {{ None => {{ {X("h")} }}, Some(x2) => {{ h }}, }}; release_heap(o5); '}[wn]
    if wn=='前' and '片腕、他' in wh: F=F.replace('release_heap(h); ','')
    R=sp(lambda a:f'read(element({a}, usize(5)))') if re_=='その場' else (f'loan_read(b) {{ |j| rd(array_span(j@data)) }}' if loc else 'rd(array_span(wb@data))')
    if re_=='関数': R=sp(lambda a:f'let a9 = {a}; five(a9)')
    b=(G if wn=='前' else '')+F+('' if wn=='前' else G)+f'let ans = {R}; '
    if ho=='積を渡して返す': i=b.index('release_heap(o5); '); S=lambda z:re.sub(r'(?<![\w@])b(?=[@);])','bb',z); b=b[:i]+S(b[i:]); fin=S(fin)
    H='struct Buf { data: HeapArray<u8>, n: usize }\nstruct Two { b: Buf, h: HeapArray<u8> }\nfn sw(w: ref<write,Buf>, h: HeapArray<u8>) -> HeapArray<u8> { replace(w@data, h) }\nfn sm(w: ref<write,Buf>, h: HeapArray<u8>, e: bool) -> HeapArray<u8> { if (e) { return h; } else { unit }; replace(w@data, h) }\nfn tw(b: Buf, h: HeapArray<u8>) -> Two { let Buf { data, n } = b; Two { b: Buf { data: h, n: n }, h: data } }\nfn five(a: span<read,u8>) -> u8 { if (usize(5) < len(a)) { read(element(a, usize(5))) } else { u8(0) } }\n'
    o2='if (e) { Option<u8>::None } else { Option<u8>::Some(u8(1)) }'
    if re_=='関数': H=H.replace('{ if (usize(5) < len(a)) { read(element(a, usize(5))) } else { u8(0) } }','{ read(element(a, usize(5))) }')
    if loc: g=f'let b = Buf {{ data: h0, n: usize(8) }}; let o2 = {o2}; {b}{fin}ans'
    else:
        H+=f'fn m0(wb: ref<write,Buf>, h: HeapArray<u8>, c: bool, e: bool, o2: Option<u8>) -> u8 {{ {b}ans }}\n'
        g=f'let b = Buf {{ data: h0, n: usize(8) }}; let ans = loan_write(b) {{ |w| m0(w, h, c, e, {o2}) }}; let Buf {{ data: z1, n: z2 }} = b; release_heap(z1); ans'
    return H+f'export(c) fn go(c: bool, e: bool, m: usize) -> u8 {{ match try_heap_array<u8>(usize(8)) {{ None => {{ u8(0) }}, Some(h0) => {{ match try_heap_array<u8>({U}) {{ None => {{ release_heap(h0); u8(0) }}, Some(h) => {{ {g} }}, }} }}, }} }}\nfn main() -> unit {{ unit }}\n'
def bad(k):
    hd,fa,wh,ho,wn,ln,re_=k
    for c,e,m in itertools.product((0,1),(0,1),(2,8)):
        V=8; nw={'2':2,'8':8,'m':m}[ln]
        def upd(V): return V if ho=='途中で出る関数' and e else nw
        if wn=='前': V=upd(V)
        if wh=='片腕、他は出る' and c: continue
        if fa!='作った時' and V<8: continue
        if wn in('後','くり返し') or wn in('腕','match の腕') and e: V=upd(V)
        elif wn=='出る腕' and e: continue
        if V<8: return True
    return False
L=[c for c in L if text(c)]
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
        print('  良の受理/断り',[{k:(sum(r[0]==0 for x,r in zip(X,R) if not x[1] and L[x[0]][j]==k),sum(r[0]!=0 for x,r in zip(X,R) if not x[1] and L[x[0]][j]==k)) for k in dict.fromkeys(c[j] for c in L)} for j in range(7)])
