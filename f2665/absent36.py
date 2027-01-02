"""作らない変種がある直和の match（P本線 `1e629612`、expect_every_tag）。来ない腕を「来るかもしれない」とする時、来る腕の誤りが隠れないか。
作る変種×Cの中身の型×運び方×A の腕×B の腕×C の腕×その後。正解は4通りをまねて付ける。usage: absent36.py [-nN] newlangc…｜show 番号"""
import sys,re,subprocess,collections,itertools
from concurrent.futures import ThreadPoolExecutor
import sumown36 as M
class Bad(Exception): pass
IX=M.IX; OP='let O { r, a: l, d, n } = o; '; CL='close(O { r: r, a: l, d: d, n: n }); '
INIT={'AB':'if (c) { close(b); G::A(a1) } else { close(a1); G::B(b) }','AA':'if (c) { close(b); G::A(a1) } else { close(b); G::B(a1) }','A':'{ close(b); G::A(a1) }','B':'{ close(a1); G::B(b) }',
 'AC':'if (c) { close(b); G::A(a1) } else { close(a1); close(b); G::C(%s) }','C':'{ close(a1); close(b); G::C(%s) }','BD':'if (c) { close(a1); G::B(b) } else { close(a1); close(b); G::D }'}
TY={'u8':'u8(3)','bool':'true','ptr<N>':None,'Option<ptr<N>>':'Option<ptr<N>>::None','Q':'Q { p: u8(3), m: true }'}
RE='match %s { A(o) => { G::%s(o) }, B(o) => { G::%s(o) }, C(v) => { G::C(v) }, D => { G::D }, }'
CA={'そのまま':'%s','関数':'id(%s)','詰め直す':RE%('%s','A','B'),'入れ替える':RE%('%s','B','A'),'くり返し':'loop (i = u8(0), x = %s) { if (i < u8(3)) { continue(i + u8(1), x); } else { break x; } }',
 'くり返しで入れ替える':'loop (i = u8(0), x = %s) { if (i < u8(3)) { let y = '+RE%('x','B','A')+'; continue(i + u8(1), y); } else { break x; } }','くり返しで終えて D':'loop (i = u8(0), x = %s) { if (i < u8(1)) { match x { A(o) => { close(o) }, B(o) => { close(o) }, C(v) => { unit }, D => { unit }, }; continue(i + u8(1), G::D); } else { break x; } }'}
AR={'終える':'close(o); u8(1)','忘れる':'u8(1)','2度終える':'close(o); close(o); u8(1)','n の番号':OP+'let z = '+IX%'n'+'; '+CL+'z','k の番号':OP+'let y = loan_read(d) { |s| let w = ref_from_ptr(read, r, s); read(w@k) }; let z = '+IX%'y'+'; '+CL+'z',
 '前の ptr':OP+'let y = loan_read(d) { |s| let w = ref_from_ptr(read, pr, s); read(w@k) }; '+CL+'u8(1)','9を出す':'close(o); u8(9)','終えて return':'close(o); return u8(1);','忘れて return':'return u8(1);'}
CC={'1を出す':'u8(1)','return':'return u8(1);','9を出す':'u8(9)'}
AF={'そのまま':'z','z の番号':IX%'z','前の ptr':'let f = lifetime_domain(); let y = loan_read(f) { |s| let w = ref_from_ptr(read, pr, s); read(w@k) }; finalize_domain(f); y'}
L=[c for c in itertools.product(INIT,TY,CA,AR,AR,CC,AF) if (c[2]!='そのまま' or 1) and not(c[0]in('AC','C') and TY[c[1]] is None) and (c[3]=='終える' or c[4] in('終える',c[3]))]
def text(c):
    i,t,ca,A,B,C,af=c; h=M.H.replace('C(u8), }',f'C({t}), D, }}').replace('C(v) => { unit }, }','C(v) => { unit }, D => { unit }, }').replace('sum G','struct Q { p: u8, m: bool }\nsum G'); g=INIT[i]%TY[t] if '%' in INIT[i] else INIT[i]
    return M.go('C2:let O { r: pr, a: pa, d: pd, n: pn } = a; let a1 = O { r: pr, a: pa, d: pd, n: pn }; let g0 = '+g+'; let g = '+CA[ca]%'g0'+'; let z = match g { A(o) => { '+AR[A]+' }, B(o) => { '+AR[B]+' }, C(v) => { '+CC[C]+' }, D => { u8(1) }, }; '+AF[af]).replace(M.H,h).replace('export(c)','fn id(g: G) -> G { g }\nexport(c)')
def bad(c):
    i,t,ca,A,B,C,af=c
    for cc in(0,1):
        v,o={'AB':('A','a') if cc else('B','b'),'AA':('A','a') if cc else('B','a'),'A':('A','a'),'B':('B','b'),'AC':('A','a') if cc else('C',0),'C':('C',0),'BD':('B','b') if cc else('D',0)}[i]
        if ca in('入れ替える','くり返しで入れ替える') and v in 'AB': v={'A':'B','B':'A'}[v]
        if ca=='くり返しで終えて D': v='D'
        if v=='D': z=1
        elif v=='C':
            if C=='return': continue
            z=9 if C=='9を出す' else 1
        else:
            k={'A':A,'B':B}[v]
            if k in('忘れる','2度終える','忘れて return') or k in('n の番号','k の番号') and o=='b' or k=='前の ptr' and o!='a': return True
            if k=='終えて return': continue
            z=9 if k=='9を出す' else 1
            if k in('n の番号','k の番号'): z=2
        if af=='前の ptr' or af=='z の番号' and z>3: return True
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
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[2] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[2] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(m,(x[0],)+x[1]) for x,(r,m) in zip(X,R) if r and not x[2]]; print('  断る良の例',ex)
