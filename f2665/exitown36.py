"""語A × 途中の出口（#2596、Tの leaves.py が行8-2で見つけた軸）：持ち主を受け取って返す（終える）関数 f が、途中で出る関数 g を呼び、その後linkをたどって別の関数で書く。
g の動き × g の出方 × 根に初めて着く所 × g の後 × f の出方 × 返すか終えるか × 前のlink × 書く数の向き × 見る物 × 間に `ptr` だけの関数を挟むか。正解は4通りの条件をまねて付ける。
usage: exitown36.py [-nN] 基準 候補…｜show 番号｜固定　　（N はどの軸の大きさとも約数を持たない数。7、11、13）"""
import sys,re,subprocess,collections,itertools,hashlib,os
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; S='s: ref<read,LifetimeDomain>'
ACT=['next=q','next=None','next=r','r.k','q.k','先.k']
FORM=['いつも','腕','先に出る','書いて出る','くり返しの break','match の腕で出る']
TOUCH=['着かない','r に着く','先にも着く']
AFTER=['何もしない','たどって関数で書く','たどって書く','r.k を関数で書く','g をもう一度']
OUT=['まっすぐ','g の前に出る','g の後に出る']; FIN=['返す','終える']; NX=[None,'z','q']; SEE=['r.k','q.k','z.k','先.k']; MID=['f の中で','ptr だけの関数を挟む','入口が ptr だけの関数を呼ぶ']
INL=os.environ.get('INLINE')   # 1 なら、g を呼ばずに、同じ文をその場に書く（腕とくり返しの合流）
if INL: FORM=['いつも','腕','くり返しの break','両腕で着く','中の腕','match の腕','もう1度たどる']
L=[c for c in itertools.product(ACT,FORM,TOUCH,AFTER,OUT,FIN,NX,(0,1),SEE,MID) if not(c[5]=='終える' and c[8] in('r.k','先.k')) and not(c[5]=='終える' and c[9][0]=='入')]
def st(p,f,v): return f'{{ let w = ref_from_ptr(write, {p}, s); store(w@{f}, {v}) }}; '
def nxt(p,i): return f'let l{i} = {{ let j = ref_from_ptr(read, {p}, s); read(j@next) }}; '
def follow(p,i,t): return nxt(p,i)+f'match l{i} {{ None => {{ unit }}, Some(h{i}) => {{ {t("h%d"%i)}unit }}, }}; '
def act(a,v):
    return {'next=q':st('r','next',OP+'::Some(q)'),'next=None':st('r','next',OP+'::None'),'next=r':st('r','next',OP+'::Some(r)'),'r.k':st('r','k',v),'q.k':st('q','k',v),'先.k':follow('r',1,lambda h:st(h,'k',v))}[a]
def text(c):
    a,fo,to,af,ou,fi,nx,fl,see,mi=c; v,v0=('u8(1)','u8(9)') if fl else ('u8(9)','u8(1)'); A=act(a,v)
    RQ='{ let j8 = ref_from_ptr(read, r, s); let k8 = read(j8@k); let j9 = ref_from_ptr(read, q, s); let k9 = read(j9@k); unit }; '
    g={'両腕で着く':f'if (c) {{ {A}unit }} else {{ {RQ}unit }}; unit','中の腕':f'if (c) {{ if (c) {{ {A}unit }} else {{ unit }}; unit }} else {{ unit }}; unit','match の腕':f'let m = if (c) {{ Option<u8>::None }} else {{ Option<u8>::Some(u8(1)) }}; match m {{ None => {{ {A}unit }}, Some(x) => {{ unit }}, }}; unit','もう1度たどる':f'if (c) {{ {A}unit }} else {{ unit }}; {RQ}{A}unit','いつも':A+'unit','腕':f'if (c) {{ {A}unit }} else {{ unit }}; unit','先に出る':f'if (c) {{ return unit; }} else {{ unit }}; {A}unit','書いて出る':f'if (c) {{ {A}return unit; }} else {{ unit }}; unit',
       'くり返しの break':f'loop (i = u8(0)) {{ if (c) {{ break unit; }} else {{ if (i < u8(2)) {{ {A}continue(i + u8(1)); }} else {{ break unit; }} }} }}; unit',
       'match の腕で出る':f'let m = if (c) {{ Option<u8>::None }} else {{ Option<u8>::Some(u8(1)) }}; match m {{ None => {{ return unit; }}, Some(x) => {{ unit }}, }}; {A}unit'}[fo]
    H=f'struct N {{ k: u8, next: {OP} }}\nstruct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain }}\nfn g(r: ptr<N>, q: ptr<N>, {S}, c: bool) -> unit {{ {g} }}\nfn put(t: ptr<N>, {S}) -> unit {{ {st("t","k",v)}unit }}\n'
    ld=lambda t:f'loan_read(d) {{ |s| {t}unit }}; '
    T={'着かない':'','r に着く':ld('let j0 = ref_from_ptr(read, r, s); let k0 = read(j0@k); '),'先にも着く':ld(follow('r',0,lambda h:f'let j0 = ref_from_ptr(read, {h}, s); let k0 = read(j0@k); '))}[to]
    G=ld('g(r, q, s, c); ') if not INL else ld('{ '+g+' }; ')
    F={'何もしない':'','たどって関数で書く':ld(follow('r',2,lambda h:f'put({h}, s); ')),'たどって書く':ld(follow('r',2,lambda h:st(h,'k',v))),'r.k を関数で書く':ld('put(r, s); '),'g をもう一度':(ld('g(r, q, s, e); ') if not INL else ld('let c = e; { '.replace('let c = e; ','')+re.sub(r'if \(c\)','if (e)',g)+' }; '))}[af]
    if mi[0]!='f':  # 受け取った ptr だけで同じ事をする関数 m。その要約を f が使う
        o=lambda t:t.replace('loan_read(d) { |s| ','{ '); X0='if (e) { return unit; } else { unit }; '
        H+=f'fn m(r: ptr<N>, q: ptr<N>, {S}, c: bool, e: bool) -> unit {{ {o(T)}{X0 if ou=="g の前に出る" else ""}{o(G)}{X0 if ou=="g の後に出る" else ""}{o(F)}unit }}\n'; T=G=''; F=ld('m(r, q, s, c, e); ')
    end='let e1 = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e1)); '
    R='Own { r: r, a: a, d: d }' if fi=='返す' else end+'d'; X=f'if (e) {{ '+(f'return {R};' if fi=='返す' else end+'return d;')+' } else { unit }; '
    b=F+R if mi[0]!='f' else T+(X if ou=='g の前に出る' else '')+G+(X if ou=='g の後に出る' else '')+F+R
    if mi[0]!='入': H+=f'fn f(o: Own, q: ptr<N>, c: bool, e: bool) -> {"Own" if fi=="返す" else "LifetimeDomain"} {{ let Own {{ r, a, d }} = o; {b} }}\n'
    rd=lambda p:f'loan_read(d) {{ |s| let j = ref_from_ptr(read, {p}, s); read(j@k) }}'
    V={'r.k':rd('r'),'q.k':rd('q'),'z.k':rd('z'),'先.k':'loan_read(d) { |s| '+nxt('r',5)+'match l5 { None => { u8(0) }, Some(h) => { let j = ref_from_ptr(read, h, s); read(j@k) }, } }'}[see]
    E=lambda n:f'let e{n} = loan_exclusive_read(d) {{ |w| destroy({n}, w) }}; deallocate(a{n}, erase_slot<N>(e{n})); '
    b=(f'loan_read(d) {{ |s| {st("r","next",OP+"::Some("+nx+")")}unit }}; ' if nx else '')+('let Own { r, a, d } = f(Own { r: r, a: ar, d: d }, q, c, e); ' if fi=='返す' else 'let d = f(Own { r: r, a: ar, d: d }, q, c, e); ')
    if mi[0]=='入': b=b.replace('let Own { r, a, d } = f(Own { r: r, a: ar, d: d }, q, c, e); ',F+'let a = ar; ')
    b+=f'let ix = {V}; let ta = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let ans = loan_read(ta) {{ |j| read(element(array_span(j), usize(ix))) }}; '+(end if fi=='返す' else '')+E('q')+E('z')+'finalize_domain(d); ans'
    for i,n in reversed(list(enumerate('rqz'))):
        b=f'match try_allocate_one<N>() {{ None => {{ {"".join(E(m) for m in "rqz"[:i])}finalize_domain(d); u8(0) }}, Some(y{n}) => {{ let OneBacking {{ allocation: a{n}, raw: w{n} }} = y{n}; let i{n} = into_slot<N>(w{n}); let {n} = loan_read(d) {{ |s| initialize(i{n}, N {{ k: {v0}, next: {OP}::None }}, s) }}; {b} }}, }}'
    return H+f'export(c) fn go(c: bool, e: bool) -> u8 {{ let d = lifetime_domain(); {b} }}\nfn main() -> unit {{ unit }}\n'
def bad(x):
    a,fo,to,af,ou,fi,nx,fl,see,mi=x; v,v0=(1,9) if fl else (9,1)
    for c,e in itertools.product((0,1),(0,1)):
        K=dict(r=v0,q=v0,z=v0); X=[nx]
        def g(c):
            if fo in('腕','書いて出る','中の腕','match の腕') and not c or fo=='両腕で着く' and not c or fo in('先に出る','くり返しの break','match の腕で出る') and c: return
            if a[:4]=='next': X[0]={'q':'q','None':None,'r':'r'}[a[5:]]
            elif a=='先.k':
                if X[0]: K[X[0]]=v
            else: K[a[0]]=v
        if not(ou=='g の前に出る' and e):
            g(c)
            if not(ou=='g の後に出る' and e):
                if af in('たどって関数で書く','たどって書く'):
                    if X[0]: K[X[0]]=v
                elif af[:3]=='r.k': K['r']=v
                elif af[0]=='g': g(e)
        t=K[see[0]] if see!='先.k' else K[X[0]] if X[0] else 0
        if t>3: return True
    return False
def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1],q.stderr[:150]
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
        print(K,dict(collections.Counter(('悪' if x[1] else '良',r[1] or ('受理' if r[0]==0 else '?')) for x,r in zip(X,R)).most_common(12)))
        h=[x[0] for x,r in zip(X,R) if r[0]==0 and x[1]]; print('  !!! 誤受理',len(h),[(i,)+L[i] for i in h[:5]])
        if h: print('   ',[dict(collections.Counter(L[i][j] for i in h)) for j in range(10)])
        if base:
            lo=[x[0] for x,u,w in zip(X,base,R) if u[0]==0 and w[0] and not x[1]]; print('  失う良',len(lo),[(i,)+L[i] for i in lo[:3]],'新しい良',sum(u[0]!=0 and w[0]==0 and not x[1] for x,u,w in zip(X,base,R)),'*** この版だけの悪の受理',sum(u[0]!=0 and w[0]==0 and x[1] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(r[1],((x[0],)+L[x[0]],r[2])) for x,r in zip(X,R) if r[0] and not x[1]]; print('  断る良の例',ex)
