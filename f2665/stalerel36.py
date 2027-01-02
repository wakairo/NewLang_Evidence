"""stale36.py の続き：2つの物の関係 A <= B を知った後、片方を替えて、前の関係を使う（#2703）。
A の場所 × B の場所 × 知り方 × 知った所 × 替え方 × 替えた所 × 替えた値 × どちらを替えるか × 使い方。正解は入力の組をまねて付ける。
使い方「4つの表」は B<4 を先に確かめて表[A]、「2つの表」は替えた後に assert(B<2) と言い、2つの表[A]（前の関係を信じると誤る）。
usage: stalerel36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,re,itertools,collections,hashlib
import stale36 as Z
from stale36 import OP,Out,one
from concurrent.futures import ThreadPoolExecutor
AC=['変数','積の欄','配列の要素','根の欄','ref']; BC=['変数','積の欄','linkの先の欄']
FA=['関係、上','上、関係','写しとの関係']; WH=['まっすぐ','両方の腕','片腕、他は出る','くり返しの中']; HO=['その場','関数','途中で出る関数','丸ごと']
L=[c for c in itertools.product(AC,BC,FA,WH,HO,Z.WHEN,Z.VAL,['A','B'],['4つの表','2つの表']) if not(c[5]=='無し' and(c[4]!='その場' or c[6]!='9' or c[7]!='A')) and not(c[4]=='丸ごと' and c[7]=='A' and c[0]=='ref') and not(c[0]=='ref' and c[1]=='linkの先の欄')]
RB={'変数':'m','積の欄':'pm@a','linkの先の欄':Z.RD['linkの先の欄']}
def wr(side,ce,ho,z):
    t=Z.wr(ce,ho,z)
    return t if side=='A' or ce=='linkの先の欄' else t.replace('loan_write(v)','loan_write(m)').replace('loan_write(p','loan_write(pm')
def text(c):
    ac,bc,fa,wh,ho,wn,va,sd,us=c; A,B=Z.RD[ac],RB[bc]; z={'9':'u8(9)','y':'y','1':'u8(1)'}[va]; U=wr(sd,ac if sd=='A' else bc,ho,z)
    def fact(i):
        rel=f'let a{i} = {A}; let b{i} = {B}; assert(a{i} <= b{i}); ' if fa!='写しとの関係' else f'let b{i} = {B}; let k{i} = b{i}; let a{i} = {A}; assert(a{i} <= k{i}); '
        if ac in('変数','積の欄') and bc in('変数','積の欄') and fa!='写しとの関係': rel=f'assert({A} <= {B}); '
        up=(f'assert({B} < u8(4)); ' if bc!='linkの先の欄' else f'let g{i} = {B}; assert(g{i} < u8(4)); ') if us=='4つの表' else ''
        return up+rel if fa=='上、関係' else rel+up
    F={'まっすぐ':lambda:fact(1),'両方の腕':lambda:f'if (c) {{ {fact(1)}unit }} else {{ {fact(2)}unit }}; ','片腕、他は出る':lambda:f'if (c) {{ return u8(1); }} else {{ {fact(1)}unit }}; ','くり返しの中':lambda:f'let lf = loop (i = u8(0)) {{ {fact(1)}if (i < u8(1)) {{ continue(i + u8(1)); }} else {{ break unit; }} }}; '}[wh]()
    G={'無し':'','後':U,'前':U,'腕':f'if (e) {{ {U}unit }} else {{ unit }}; ','出る腕':f'if (e) {{ {U}return u8(0); }} else {{ unit }}; ','くり返し':f'let lg = loop (i = u8(0)) {{ if (i < u8(2)) {{ {U}continue(i + u8(1)); }} else {{ break unit; }} }}; ','match の腕':f'match o2 {{ None => {{ {U}unit }}, Some(x2) => {{ unit }}, }}; '}[wn]
    b=(G if wn=='前' else '')+F+('' if wn=='前' else G)
    if us=='2つの表': b+=f'let gg = {B}; assert(gg < u8(2)); ' if bc=='linkの先の欄' else f'assert({B} < u8(2)); '
    b+=f'let ix = {A}; '; n=4 if us=='4つの表' else 2
    b='let v = x; let p = P { a: x, b: x }; let t = Array<u8,2> { x, x }; let m = xb; let pm = P { a: xb, b: xb }; '+b+f'let ta = Array<u8,{n}> {{ {", ".join(f"u8({i})" for i in range(n))} }}; loan_read(ta) {{ |j| read(element(array_span(j), usize(ix))) }}'
    E=lambda n:f'let e{n} = loan_exclusive_read(d) {{ |w| destroy({n}, w) }}; deallocate(a{n}, erase_slot<N>(e{n})); '; end=E('r')+E('q')+'finalize_domain(d); '
    o2='if (e) { Option<u8>::None } else { Option<u8>::Some(x) }'; H=f'struct N {{ k: u8, next: {OP} }}\nstruct P {{ a: u8, b: u8 }}\nfn put(w: ref<write,u8>, z: u8) -> unit {{ store(w, z) }}\nfn may(w: ref<write,u8>, z: u8, e: bool) -> unit {{ if (e) {{ return unit; }} else {{ unit }}; store(w, z) }}\n'
    if ac=='根の欄' or bc=='linkの先の欄':
        b=re.sub(r'return (u8\(\d\));',lambda m:end+f'return {m[1]};',b); i=b.rindex('loan_read(ta)'); g=f'let d = lifetime_domain(); let o2 = {o2}; '+b[:i]+'let ans = '+b[i:]+'; '+end+'ans'
        for i,n in reversed(list(enumerate('rq'))):
            pre='let d = lifetime_domain(); '; g=g.replace(pre,'',1) if g.startswith(pre) else g
            g=f'match try_allocate_one<N>() {{ None => {{ {"".join(E(m) for m in "rq"[:i])}finalize_domain(d); u8(0) }}, Some(y{n}) => {{ let OneBacking {{ allocation: a{n}, raw: w{n} }} = y{n}; let i{n} = into_slot<N>(w{n}); let {n} = loan_read(d) {{ |s| initialize(i{n}, N {{ k: {"x" if n=="r" else "xb"}, next: {OP}::None }}, s) }}; {g} }}, }}'
        g='let d = lifetime_domain(); '+g
    else: H+=f'fn m0(rx: ref<write,u8>, c: bool, e: bool, o2: Option<u8>, x: u8, xb: u8, y: u8) -> u8 {{ {b} }}\n'; g=f'let xv = x; loan_write(xv) {{ |rx| m0(rx, c, e, {o2}, x, xb, y) }}'
    return H+f'export(c) fn go(c: bool, e: bool, x: u8, xb: u8, y: u8) -> u8 {{ {g} }}\nfn main() -> unit {{ unit }}\n'
def bad(k):
    ac,bc,fa,wh,ho,wn,va,sd,us=k
    for c,e,x,xb,y in itertools.product((0,1),(0,1),(1,3,9),(1,3,9),(1,9)):
        V=dict(A=x,B=xb)
        def upd():
            if not(ho=='途中で出る関数' and e): V[sd]={'9':9,'y':y,'1':1}[va]
        if wn=='前': upd()
        if wh=='片腕、他は出る' and c: continue
        if V['A']>V['B'] or us=='4つの表' and V['B']>3: continue
        if wn in('後','くり返し') or wn in('腕','match の腕') and e: upd()
        elif wn=='出る腕' and e: continue
        if us=='2つの表' and V['B']>1: continue
        if V['A']>(3 if us=='4つの表' else 1): return True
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
        if h: print('   ',[dict(collections.Counter(L[i][j] for i in h)) for j in range(9)])
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[1] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[1] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(r[1],((x[0],)+L[x[0]],r[2])) for x,r in zip(X,R) if r[0] and not x[1]]; print('  断る良の例',ex)
        if n>1: print('  良の受理/断り',[{k:(sum(r[0]==0 for x,r in zip(X,R) if not x[1] and L[x[0]][j]==k),sum(r[0]!=0 for x,r in zip(X,R) if not x[1] and L[x[0]][j]==k)) for k in dict.fromkeys(c[j] for c in L)} for j in range(9)])
