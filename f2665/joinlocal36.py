"""腕やくり返しの合流の後で、局所変数を指すlinkをたどる形（#2596 行8-2の候補で新しく通る）。正解は (c,e) の4通りをまねて付ける。終わった局所変数へ着く本も悪。
usage: joinlocal36.py 基準 候補…｜show 番号"""
import sys,re,subprocess,collections,itertools
from concurrent.futures import ThreadPoolExecutor
O='Option<ptr<N>>'
H=f'struct N {{ k: u8, next: {O} }}\nfn put(w: ref<write,N>, v: u8) -> unit {{ store(w@k, v) }}\nfn link(w: ref<write,{O}>, v: {O}) -> unit {{ store(w, v) }}\n'
P=lambda v:f'{{ loan_read({v}) {{ |r| ptr_from_ref(r) }} }}'
SL=lambda o,v,fn=0:f'loan_write({o}@next) {{ |w| '+(f'link(w, {v})' if fn else f'store(w, {v})')+' }; '
S=lambda v:f'{O}::Some({v})'
JO={'aか無し':('if (c) { '+SL('h',S('pa'))+'unit } else { unit }; ',lambda c,e:'a' if c else None),
 'aかb':('if (c) { '+SL('h',S('pa'))+'unit } else { '+SL('h',S('pb'))+'unit }; ',lambda c,e:'a' if c else 'b'),
 '前のbかa':(SL('h',S('pb'))+'if (c) { '+SL('h',S('pa'))+'unit } else { unit }; ',lambda c,e:'a' if c else 'b'),
 '前のbか無し':(SL('h',S('pb'))+f'if (c) {{ {SL("h",O+"::None")}unit }} else {{ unit }}; ',lambda c,e:None if c else 'b'),
 '関数で':('if (c) { '+SL('h',S('pa'),1)+'unit } else { '+SL('h',S('pb'),1)+'unit }; ',lambda c,e:'a' if c else 'b'),
 '自分か a':(SL('h',S('pa'))+'if (c) { let ph = '+P('h')+'; '+SL('h',S('ph'))+'unit } else { unit }; ',lambda c,e:'h' if c else 'a'),
 '二重の if':('if (c) { '+SL('h',S('pa'))+'if (e) { '+SL('h',S('pb'))+'unit } else { unit }; unit } else { unit }; ',lambda c,e:('b' if e else 'a') if c else None),
 '腕の中の局所':(SL('h',S('pa'))+f'if (c) {{ let x = N {{ k: u8(1), next: {O}::None }}; let px = '+P('x')+'; '+SL('h',S('px'))+'unit } else { unit }; ',lambda c,e:'終' if c else 'a'),
 '腕の中の局所を戻す':(SL('h',S('pa'))+f'if (c) {{ let x = N {{ k: u8(1), next: {O}::None }}; let px = '+P('x')+'; '+SL('h',S('px'))+SL('h',S('pb'))+'unit } else { unit }; ',lambda c,e:'b' if c else 'a'),
 'くり返しで a':('let u = loop (i = usize(0)) { if (i < usize(3)) { '+SL('h',S('pa'))+'continue(i + usize(1)); } else { break unit; } }; ',lambda c,e:'a'),
 'くり返しの中の局所':(f'let u = loop (i = usize(0)) {{ if (i < usize(3)) {{ let x = N {{ k: u8(1), next: {O}::None }}; let px = '+P('x')+'; '+SL('h',S('px'))+'continue(i + usize(1)); } else { break unit; } }; ',lambda c,e:'終')}
AC=['なし','aに9','bに9','hに9','eならaに9','aごと9','bごと9','関数でaに9','aに9、後で1','aを写す','hを無しへ','hをbへ','hをもう一度a へ','eならhをbへ','先の先へ','pで9（書く貸出し）']
def act(a,i):
    K=lambda v,n,f=0:f'loan_write({v}) {{ |w| '+(f'put(w, u8({n}))' if f else f'store(w@k, u8({n}))')+' }; '
    W=lambda v:f'loan_write({v}) {{ |w| store(w, N {{ k: u8(9), next: {O}::None }}) }}; '
    return {'なし':'','aに9':K('a',9),'bに9':K('b',9),'hに9':K('h',9),'eならaに9':'if (e) { '+K('a',9)+'unit } else { unit }; ','aごと9':W('a'),'bごと9':W('b'),'関数でaに9':K('a',9,1),'aに9、後で1':K('a',9)+K('a',1),'aを写す':f'let m{i} = a; ','hを無しへ':SL('h',O+'::None'),'hをbへ':SL('h',S('pb')),'hをもう一度a へ':SL('h',S('pa')),'eならhをbへ':'if (e) { '+SL('h',S('pb'))+'unit } else { unit }; ','先の先へ':SL('a',S('pb')),'pで9（書く貸出し）':f'let l{i} = h@next; match l{i} {{ None => {{ unit }}, Some(p) => {{ loan_read_ptr(p) {{ |r| unit }} }}, }}; '}[a]
US=['linkの先のk','同じlinkを先に読んでおく','aの貸出しの中','先の先のk','関数でたどる']
L=list(itertools.product(JO,AC,AC,US,(0,1)))
L=[c for c in L if not(c[1]=='なし' and c[2]!='なし')]
def text(c):
    j,a1,a2,u,early=c
    IX=lambda v:f'{{ let ta = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; loan_read(ta) {{ |j| read(element(array_span(j), usize({v}))) }} }}'
    rd=lambda p:f'{{ let kk = loan_read_ptr({p}) {{ |r| read(r@k) }}; {IX("kk")} }}'
    body=JO[j][0]; pre=post=''
    if u=='同じlinkを先に読んでおく': body+='let l = h@next; '+act(a1,1)+act(a2,2)
    else: body+=act(a1,1)+act(a2,2)+'let l = h@next; '
    use=rd('p')
    if u=='先の先のk': use='{ let l2 = loan_read_ptr(p) { |r| read(r@next) }; match l2 { None => { u8(1) }, Some(p2) => { '+rd('p2')+' }, } }'
    if u=='関数でたどる': use='{ let kk = loan_read_ptr(p) { |r| kof(r) }; '+IX('kk')+' }'
    use=f'match l {{ None => {{ u8(1) }}, Some(p) => {{ {use} }}, }}'
    if u=='aの貸出しの中': use=f'loan_read(a) {{ |ra| {use} }}'
    if early: use=f'if (e) {{ return u8(1); }} else {{ unit }}; {use}'
    return H+f'fn kof(r: ref<read,N>) -> u8 {{ read(r@k) }}\nexport(c) fn go(c: bool, e: bool) -> u8 {{ let a = N {{ k: u8(1), next: {O}::None }}; let b = N {{ k: u8(1), next: {O}::None }}; let h = N {{ k: u8(1), next: {O}::None }}; let pa = {P("a")}; let pb = {P("b")}; {body}{use} }}\nfn main() -> unit {{ unit }}\n'
def bad(c):
    j,a1,a2,u,early=c
    for C,E in((0,0),(0,1),(1,0),(1,1)):
        K=dict.fromkeys('abh',1); X={'a':None,'b':None,'h':JO[j][1](C,E)}; l=X['h']
        for a in(a1,a2):
            if a in('aに9','関数でaに9') or a=='eならaに9' and E: K['a']=9
            elif a in('aごと9','bごと9'): K[a[0]]=9; X[a[0]]=None
            elif a in('bに9','hに9'): K[a[0]]=9
            elif a=='aに9、後で1': K['a']=1
            elif a=='hを無しへ': X['h']=None
            elif a=='hをbへ' or a=='eならhをbへ' and E: X['h']='b'
            elif a=='hをもう一度a へ': X['h']='a'
            elif a=='先の先へ': X['a']='b'
            elif a[0]=='p' and X['h']=='終': return True
        if u!='同じlinkを先に読んでおく': l=X['h']
        if early and E: continue
        if l=='終': return True
        if l and u=='先の先のk': l=X[l]
        if l=='終' or l and K[l]>3: return True
    return False
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='show': c=L[int(A[1])]; print('//','悪' if bad(c) else '良',*c); print(text(c)); sys.exit()
    X=[(i,c,bad(c),text(c)) for i,c in enumerate(L)]; print(len(X),'本、悪',sum(x[2] for x in X)); base=None
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1],q.stderr[:150]
    for K in A:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[3]),X))
        print(K,dict(collections.Counter(('悪' if x[2] else '良',r[1] or '受理') for x,r in zip(X,R)).most_common(20)))
        h=[x for x,r in zip(X,R) if r[0]==0 and x[2]]; print('  !!! 誤受理',len(h),[(x[0],)+x[1] for x in h][:8])
        if base:
            n=[x for x,u,w in zip(X,base,R) if u[0] and not w[0]]; print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[2] for x,u,w in zip(X,base,R)),'新しい良',len(n),dict(collections.Counter(x[1][0] for x in n)))
        base=base or R; ex={}; [ex.setdefault(r[1],((x[0],)+x[1],r[2])) for x,r in zip(X,R) if r[0] and not x[2]]; print('  断る良の例',ex)
