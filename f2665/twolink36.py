"""2つの候補があるlink（や `ptr`）の先と、もう1つの引数が同じ根になる形（#2596 の行8-2とP02）。関数は命令2つ（と、読んで返す物）。正解は条件4通りをまねて付ける。
usage: twolink36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,re,subprocess,collections,itertools,hashlib
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
OP='Option<ptr<N>>'
H=f'struct N {{ k: u8, next: {OP} }}\nfn set2(p: ptr<N>, a: ptr<N>, b: ptr<N>, c: bool, s: ref<read,LifetimeDomain>) -> unit {{ let w = ref_from_ptr(write, p, s); if (c) {{ store(w@next, {OP}::Some(a)) }} else {{ store(w@next, {OP}::Some(b)) }} }}\nfn set1(p: ptr<N>, a: ptr<N>, c: bool, s: ref<read,LifetimeDomain>) -> unit {{ let w = ref_from_ptr(write, p, s); if (c) {{ store(w@next, {OP}::Some(a)) }} else {{ unit }} }}\n'
SET=['mのlinkは x か y（腕）','mのlinkは x か y（呼出し）','mのlinkは x か None','mのlinkは x か、前の y（呼出し）','選んだ ptr']
Q=['x','y','z','m']
# 命令。t は m のlinkの先（入口で読む）、u はその時の m のlinkの先
OPS=['tに9','qに9','mに9','tに9（e）','qに9（e）','uに9','uに1','m.next=q','m.next=None','m.next=q（e）','t.next=q','q.next=t','q.next=m','q.next=None','qに1','tの値をqへ','qの値をtへ','t.next=q（e）']
US=['返した t の値','返した q の値','xの値','yの値','zの値','mの値','m.nextの先','q.nextの先','x.nextの先']
L=[c for c in itertools.product(SET,Q,OPS,OPS+['なし'],US,(0,1)) if not(c[0]=='選んだ ptr' and ('m' in c[2] or 'm' in c[3] or 'u' in c[2]+c[3] or c[1]=='m' or 'm' in c[4]))]
def fol(v,src,body): return f'match {src} {{ None => {{ unit }}, Some({v}) => {{ {body} }}, }}'
def op(o,i,sel):
    w=lambda v,t:f'{{ let w{i} = ref_from_ptr(write, {v}, s); {t} }}'; r=lambda v,f:f'{{ let r{i} = ref_from_ptr(read, {v}, s); read(r{i}@{f}) }}'; e=lambda t:f'if (e) {{ {t} }} else {{ unit }}'
    T=lambda body:body if sel else fol('t','l',body)
    return {'tに9':T(w('t',f'store(w{i}@k, u8(9))')),'qに9':w('q',f'store(w{i}@k, u8(9))'),'qに1':w('q',f'store(w{i}@k, u8(1))'),'mに9':w('m',f'store(w{i}@k, u8(9))'),'tに9（e）':e(T(w('t',f'store(w{i}@k, u8(9))'))),'qに9（e）':e(w('q',f'store(w{i}@k, u8(9))')),
     'uに9':f'let l{i} = {r("m","next")}; '+fol('u',f'l{i}',w('u',f'store(w{i}@k, u8(9))')),'uに1':f'let l{i} = {r("m","next")}; '+fol('u',f'l{i}',w('u',f'store(w{i}@k, u8(1))')),
     'm.next=q':w('m',f'store(w{i}@next, {OP}::Some(q))'),'m.next=None':w('m',f'store(w{i}@next, {OP}::None)'),'m.next=q（e）':e(w('m',f'store(w{i}@next, {OP}::Some(q))')),'t.next=q':T(w('t',f'store(w{i}@next, {OP}::Some(q))')),'t.next=q（e）':e(T(w('t',f'store(w{i}@next, {OP}::Some(q))'))),
     'q.next=t':T(w('q',f'store(w{i}@next, {OP}::Some(t))')),'q.next=m':w('q',f'store(w{i}@next, {OP}::Some(m))'),'q.next=None':w('q',f'store(w{i}@next, {OP}::None)'),
     'tの値をqへ':T(f'{{ let v{i} = {r("t","k")}; {w("q",f"store(w{i}@k, v{i})")} }}'),'qの値をtへ':T(f'{{ let v{i} = {r("q","k")}; {w("t",f"store(w{i}@k, v{i})")} }}'),'なし':'unit'}[o]
def text(c):
    st,q,o1,o2,u,deep=c; sel=st=='選んだ ptr'; P=('t: ptr<N>' if sel else 'm: ptr<N>'); rd=lambda v:f'{{ let rr = ref_from_ptr(read, {v}, s); read(rr@k) }}'
    res=rd('q') if u=='返した q の値' else rd('t') if u=='返した t の値' and sel else 'match l { None => { u8(1) }, Some(t) => { '+rd('t')+' }, }' if u=='返した t の値' else 'u8(1)'
    en='' if sel else 'let l = { let r0 = ref_from_ptr(read, m, s); read(r0@next) }; '
    F=f'fn f({P}, q: ptr<N>, e: bool, s: ref<read,LifetimeDomain>) -> u8 {{ {en}{op(o1,1,sel)}; {op(o2,2,sel)}; {res} }}\n'
    a=P[0]; G=f'fn g({P}, q: ptr<N>, e: bool, s: ref<read,LifetimeDomain>) -> u8 {{ let o = f({a}, q, e, s); o }}\n' if deep else ''
    LR=lambda t:f'loan_read(d) {{ |s| {t} }}'
    setup={SET[0]:LR(f'let w = ref_from_ptr(write, m, s); if (c) {{ store(w@next, {OP}::Some(x)) }} else {{ store(w@next, {OP}::Some(y)) }}'),SET[1]:LR('set2(m, x, y, c, s)'),SET[2]:LR(f'let w = ref_from_ptr(write, m, s); if (c) {{ store(w@next, {OP}::Some(x)) }} else {{ unit }}'),
     SET[3]:LR(f'let w = ref_from_ptr(write, m, s); store(w@next, {OP}::Some(y))')+'; '+LR('set1(m, x, c, s)'),SET[4]:'let t = if (c) { x } else { y }'}[st]
    IX=lambda v:f'{{ let ta = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; loan_read(ta) {{ |j| read(element(array_span(j), usize({v}))) }} }}'
    at=lambda v:LR(f'let r = ref_from_ptr(read, {v}, s); read(r@k)'); via=lambda v:'{ let ln = '+LR(f'let r = ref_from_ptr(read, {v}, s); read(r@next)')+f'; match ln {{ None => {{ u8(1) }}, Some(h) => {{ let kk = {at("h")}; {IX("kk")} }}, }} }}'
    use=IX('o') if '返した' in u else via({'m.nextの先':'m','q.nextの先':q,'x.nextの先':'x'}[u]) if '先' in u else f'{{ let kk = {at(u[0])}; {IX("kk")} }}'
    V=['x','y','z','m']; end=lambda n:f'let {n}e = loan_exclusive_read(d) {{ |w| destroy({n}, w) }}; deallocate({n}a, erase_slot<N>({n}e)); '; body=f'{setup}; let o = {LR(f"{chr(103) if deep else chr(102)}({a}, {q}, e, s)")}; let z9 = {use}; '+''.join(end(v) for v in reversed(V))+'finalize_domain(d); z9'
    for i in range(3,-1,-1):
        v=V[i]; body=f'match try_allocate_one<N>() {{ None => {{ '+''.join(end(w) for w in reversed(V[:i]))+f'finalize_domain(d); u8(0) }}, Some(g{v}) => {{ let OneBacking {{ allocation: {v}a, raw: {v}w }} = g{v}; let {v}s = into_slot<N>({v}w); let {v} = loan_read(d) {{ |j| initialize({v}s, N {{ k: u8(1), next: {OP}::None }}, j) }}; {body} }}, }}'
    return H+F+G+f'export(c) fn go(c: bool, e: bool) -> u8 {{ let d = lifetime_domain(); {body} }}\nfn main() -> unit {{ unit }}\n'
def bad(c):
    st,q,o1,o2,u,deep=c
    for C,E in((0,0),(0,1),(1,0),(1,1)):
        K=dict.fromkeys('xyzm',1); NX=dict.fromkeys('xyzm')
        if st in SET[:2] or st==SET[3]: NX['m']='x' if C else 'y'
        elif st==SET[2]: NX['m']='x' if C else None
        t=('x' if C else 'y') if st==SET[4] else NX['m']
        for o in(o1,o2):
            if '（e）' in o:
                if not E: continue
                o=o.replace('（e）','')
            if o in('tに9','t.next=q','q.next=t','tの値をqへ','qの値をtへ') and not t: continue
            if o[1:] in('に9','に1'):
                v={'t':t,'q':q,'m':'m','u':NX['m']}[o[0]]
                if v: K[v]=int(o[-1])
            elif 'next' in o: a,b=o.split('.next='); NX[{'m':'m','q':q,'t':t}[a]]={'q':q,'t':t,'m':'m','None':None}[b]
            elif o=='tの値をqへ': K[q]=K[t]
            elif o=='qの値をtへ': K[t]=K[q]
        r=K[q] if u=='返した q の値' else (K[t] if t else 1) if u=='返した t の値' else None
        if r is None: v={'m.nextの先':'m','q.nextの先':q,'x.nextの先':'x'}.get(u); r=(K[NX[v]] if NX[v] else 1) if v else K[u[0]]
        if r>3: return True
    return False
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='show': c=L[int(A[1])]; print('//','悪' if bad(c) else '良',*c); print(text(c)); sys.exit()
    if A[0]=='固定':
        h=hashlib.sha256(); b=0
        for c in L: t=bad(c); b+=t; h.update((text(c)+str(int(t))).encode())
        print(len(L),'本、悪',b,'sha256',h.hexdigest()); sys.exit()
    n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1; X=[(i,L[i],bad(L[i]),text(L[i])) for i in range(0,len(L),n)]; print(len(L),'本の中の',len(X),'本、悪',sum(x[2] for x in X)); base=None
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in A:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[3]),X))
        print(K,dict(collections.Counter(('悪' if x[2] else '良',m or '受理') for x,(r,m) in zip(X,R)).most_common(16)))
        h=[x for x,(r,m) in zip(X,R) if r==0 and x[2]]; print('  !!! 誤受理',len(h),[(x[0],)+x[1] for x in h][:6])
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[2] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[2] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(m,(x[0],)+x[1]) for x,(r,m) in zip(X,R) if r and not x[2]]; print('  断る良の例',ex)
