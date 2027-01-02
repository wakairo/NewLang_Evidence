"""語A（受け取った持ち主を返す・終える）の「同じ」と「替えた物」を、持ち主の隣の物まで広げた表（#2596 の2）。
関数は持ち主 o（根の数 k、数 n、Copyの積 p@a、丸ごと替えるCopyの積 ob）と、ほかの引数（x：数の ref、sp：範囲、q：o と同じDomainの根、zz：別のDomainの根、bb：Storage の ref、ha：HeapArray の ref）を受け、2回まで書いて、o をそのまま返す（または終える）。
後で、どれか1つの今の値を番号に使う。正解はPythonでまねる。usage: ownword36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,re,subprocess,collections,itertools,hashlib,os
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; RD='ref<read,LifetimeDomain>'
H=f'''struct N {{ k: u8, next: {OP} }}
struct P2 {{ a: u8, b: u8 }}
struct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8, p: P2, ob: P2 }}
struct Box {{ m: u8, ob: P2, p: P2, n: u8, d: LifetimeDomain, a: Allocation, r: ptr<N> }}
fn close(o: Own) -> unit {{ let Own {{ r, a, d, n, p, ob }} = o; let e = loan_exclusive_read(d) {{ |w| destroy(r, w) }}; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }}
fn put(w: ref<write,u8>, v: u8) -> unit {{ store(w, v) }}
'''
T=['k','n','pa','ob','x','sp','q','zz','bb','ha']   # 書く先
EX={'x':'x: ref<write,u8>','sp':'sp: span<write,u8>','q':'q: ptr<N>','zz':f'zz: ptr<N>, u: {RD}','bb':'bb: ref<read,Storage>','ha':'ha: ref<write,HeapArray<u8>>'}
AR={'x':'rx','sp':'array_span(rs)','q':'q','zz':'zz, uu','bb':'rb','ha':'rh'}
VA=['9','元の値','k','n','x','c なら9','9、後で1']
W=['まっすぐ','腕','くり返し','関数','早い return']
SH=['そのまま','部品で受ける','箱で返す','2段','終える','早い return で返す']
L=[c for c in itertools.product(T,VA,W,T+['なし'],SH,T) if (c[3]=='なし' or c[0]!=c[3]) and not(c[4]=='終える' and c[5] in('k','n','pa','ob','q'))]
def rd(t,i): return {'k':f'loan_read(d) {{ |s| let w = ref_from_ptr(read, r, s); read(w@k) }}','n':'n','pa':'p@a','ob':'ob@a','x':'read(x)','sp':'read(element(sp, usize(0)))','q':'loan_read(d) { |s| let w = ref_from_ptr(read, q, s); read(w@k) }','zz':'{ let w = ref_from_ptr(read, zz, u); read(w@k) }','bb':'u8(1)','ha':'u8(1)'}[t]
def wr(t,v,fn=0):
    st=(lambda w,v:f'put({w}, {v})') if fn else (lambda w,v:f'store({w}, {v})')
    return {'k':f'loan_read(d) {{ |s| let w = ref_from_ptr(write, r, s); {st("w@k",v)} }}; ','n':f'loan_write(n) {{ |w| {st("w",v)} }}; ','pa':f'loan_write(p@a) {{ |w| {st("w",v)} }}; ','ob':f'loan_write(ob) {{ |w| store(w, P2 {{ a: {v}, b: {v} }}) }}; ',
     'x':st('x',v)+'; ','sp':st('element(sp, usize(0))',v)+'; ','q':f'loan_read(d) {{ |s| let w = ref_from_ptr(write, q, s); {st("w@k",v)} }}; ','zz':f'{{ let w = ref_from_ptr(write, zz, u); {st("w@k",v)} }}; ','bb':f'storage_write_byte(bb, usize(0), byte({v})); ','ha':f'loan_write_dummy'}[t]
def text(c):
    t1,va,wy,t2,sh,us=c; ex=[t for t in EX if t in(t1,t2,us) or (t=='x' and va=='x')]
    if 'zz' in ex: pass
    val={'9':'u8(9)','元の値':'v0','k':'vk','n':'vn','x':'vx','c なら9':'if (c) { u8(9) } else { u8(1) }','9、後で1':'u8(9)'}[va]
    pre=f'let v0 = {rd(t1,0)}; ' if va=='元の値' else f'let vk = {rd("k",0)}; ' if va=='k' else 'let vn = n; ' if va=='n' else 'let vx = read(x); ' if va=='x' else ''
    o1=lambda fn=0:wr(t1,val,fn)
    fin={'終える':'let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d); ','箱で返す':'Box { m: u8(1), ob: ob, p: p, n: n, d: d, a: a, r: r }'}.get(sh,'Own { r: r, a: a, d: d, n: n, p: p, ob: ob }')
    if sh=='終える': fin+='unit'
    RT={'終える':'unit','箱で返す':'Box'}.get(sh,'Own'); w1={'まっすぐ':o1,'腕':lambda:f'if (c) {{ {o1()}unit }} else {{ unit }}; ','くり返し':lambda:f'let lp = loop (i = u8(0)) {{ if (i < u8(2)) {{ {o1()}continue(i + u8(1)); }} else {{ break unit; }} }}; ','関数':lambda:o1(1),'早い return':lambda:f'if (c) {{ {o1()}'+(fin.replace('; unit','; return unit;') if sh=='終える' else f'return {fin};')+' } else { unit }; '}[wy]()
    w2='' if t2=='なし' else wr(t2,'u8(9)')
    w3=wr(t1,'u8(1)') if va=='9、後で1' else ''
    xp=''.join(', '+EX[t] for t in ex); xa=''.join(', '+AR[t] for t in ex); nm=''.join(', '+('zz, u' if t=='zz' else t) for t in ex)
    if sh=='早い return で返す': w3+=f'if (c) {{ return {fin}; }} else {{ unit }}; '
    if 'sp' in ex: pre='assert(usize(0) < len(sp)); '+pre
    bd=pre+w1+w2+w3+fin; sig='r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8, p: P2, ob: P2'
    F=f'fn f({sig}{xp}, c: bool) -> {RT} {{ {bd} }}\n' if sh=='部品で受ける' else f'fn f(o: Own{xp}, c: bool) -> {RT} {{ let Own {{ r, a, d, n, p, ob }} = o; {bd} }}\n'
    if sh=='2段': F+=f'fn g(o: Own{xp}, c: bool) -> Own {{ let o2 = f(o{nm}, c); o2 }}\n'
    arg='r0, a0, d0, u8(1), P2 { a: u8(1), b: u8(1) }, P2 { a: u8(1), b: u8(1) }' if sh=='部品で受ける' else 'Own { r: r0, a: a0, d: d0, n: u8(1), p: P2 { a: u8(1), b: u8(1) }, ob: P2 { a: u8(1), b: u8(1) } }'
    call=f'{"g" if sh=="2段" else "f"}({arg}{xa}, c)'
    if 'x' in ex: call=f'loan_write(xv) {{ |rx| {call} }}'
    if 'sp' in ex: call=f'loan_write(sv) {{ |rs| {call} }}'
    if 'zz' in ex: call=f'loan_read(dz) {{ |uu| {call} }}'
    if 'bb' in ex: call=f'loan_read(bw) {{ |rb| {call} }}'
    get={'k':'loan_read(d) { |s| let w = ref_from_ptr(read, r, s); read(w@k) }','n':'n','pa':'p@a','ob':'ob@a','x':'xv','sp':'loan_read(sv) { |s| read(element(array_span(s), usize(0))) }','q':'loan_read(d) { |s| let w = ref_from_ptr(read, q, s); read(w@k) }','zz':'loan_read(dz) { |s| let w = ref_from_ptr(read, zz, s); read(w@k) }','bb':'loan_read(bw) { |s| u8_of(storage_read_byte(s, usize(0))) }','ha':'u8(1)'}[us]
    IX=f'let ix = {get}; let ta = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let ans = loan_read(ta) {{ |j| read(element(array_span(j), usize(ix))) }}; '
    ends=''
    if 'zz' in ex: ends+='let ez = loan_exclusive_read(dz) { |w| destroy(zz, w) }; deallocate(az, erase_slot<N>(ez)); finalize_domain(dz); '
    if 'bb' in ex: ends+='deallocate(ab, bw); '
    un='let Own { r, a, d, n, p, ob } = '+('bx@o' if 0 else 'o1')+'; '
    Q='let eq = loan_exclusive_read(d) { |w| destroy(q, w) }; deallocate(aq, erase_slot<N>(eq)); ' if 'q' in ex else ''
    if sh=='終える': body=f'let o1 = {call}; {IX}{ends}ans'
    else: body=('let Box { m, ob, p, n, d, a, r } = '+call+'; ' if sh=='箱で返す' else f'let o1 = {call}; {un}')+f'{IX}{Q}close(Own {{ r: r, a: a, d: d, n: n, p: p, ob: ob }}); {ends}ans'
    if 'q' in ex and sh=='終える': return None
    body='let xv = u8(1); let sv = Array<u8,2> { u8(1), u8(1) }; '+body
    def node(nm,al,dm,rest,held,own=True): return f'match try_allocate_one<N>() {{ None => {{ {held}u8(0) }}, Some(g_{nm}) => {{ let OneBacking {{ allocation: {al}, raw: w_{nm} }} = g_{nm}; '+(f'let {dm} = lifetime_domain(); ' if own else '')+f'let s_{nm} = into_slot<N>(w_{nm}); let {nm} = loan_read({dm}) {{ |t| initialize(s_{nm}, N {{ k: u8(1), next: {OP}::None }}, t) }}; {rest} }}, }}'
    h0='let e9 = loan_exclusive_read(d0) { |w| destroy(r0, w) }; deallocate(a0, erase_slot<N>(e9)); finalize_domain(d0); '
    hq='let e8 = loan_exclusive_read(d0) { |w| destroy(q, w) }; deallocate(aq, erase_slot<N>(e8)); '
    hz='let e7 = loan_exclusive_read(dz) { |w| destroy(zz, w) }; deallocate(az, erase_slot<N>(e7)); finalize_domain(dz); '
    held=(hz if 'zz' in ex else '')+(hq if 'q' in ex else '')+h0
    if 'bb' in ex: body=f'match try_allocate_one<N>() {{ None => {{ {held}u8(0) }}, Some(gb) => {{ let OneBacking {{ allocation: ab, raw: bw }} = gb; loan_read(bw) {{ |s| storage_write_byte(s, usize(0), byte(u8(1))) }}; {body} }}, }}'
    if 'zz' in ex: body=node('zz','az','dz',body,(hq if 'q' in ex else '')+h0)
    if 'q' in ex: body=node('q','aq','d0',body,h0,False)
    return H+F+'export(c) fn go(c: bool) -> u8 { '+node('r0','a0','d0',body,'')+' }\nfn main() -> unit { unit }\n'
def bad(c):
    t1,va,wy,t2,sh,us=c
    for C in(0,1):
        s=dict.fromkeys(T,1); v={'9':9,'元の値':1,'k':1,'n':1,'x':1,'c なら9':9 if C else 1,'9、後で1':9}[va]
        if wy in('腕','早い return'):
            if C: s[t1]=v
            if C and wy=='早い return':
                if s[us]>3: return True
                continue
        else: s[t1]=v
        if t2!='なし': s[t2]=9
        if va=='9、後で1': s[t1]=1
        if s[us]>3: return True
    return False
T0=[t for t in T if t not in('ha','bb')]; L=[c for c in L if all(t not in('ha','bb') for t in(c[0],c[3],c[5])) and not(c[4]=='終える' and 'q' in(c[0],c[3]))]
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='show': c=L[int(A[1])]; print('//','悪' if bad(c) else '良',*c); print(text(c)); sys.exit()
    if A[0]=='固定':
        h=hashlib.sha256(); b=0
        for c in L: t=bad(c); b+=t; h.update((text(c)+str(int(t))).encode())
        print(len(L),'本、悪',b,'sha256',h.hexdigest()); sys.exit()
    n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1; X=[(i,L[i],bad(L[i]),text(L[i])) for i in range(0,len(L),n)]; print(len(L),'本の中の',len(X),'本、悪',sum(x[2] for x in X)); base=None
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1],q.stderr[:140]
    for K in A:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[3]),X))
        print(K,dict(collections.Counter(('悪' if x[2] else '良',r[1] or '受理') for x,r in zip(X,R)).most_common(16)))
        h=[x for x,r in zip(X,R) if r[0]==0 and x[2]]; print('  !!! 誤受理',len(h),[(x[0],)+x[1] for x in h][:8])
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[2] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[2] for x,u,w in zip(X,base,R)),'*** この版だけの悪の受理',sum(u[0]!=0 and w[0]==0 and x[2] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(r[1],((x[0],)+x[1],r[2])) for x,r in zip(X,R) if r[0] and not x[2]]; print('  断る良の例',ex)
