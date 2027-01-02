"""語A：持ち主 o と、別に渡した `ptr` q が同じ根、linkの先、別の根になる形。関数は2つの事をして、o を返すか、根を終えてDomainだけ返す。
後で、数、根の中身、q の中身、linkの先の中身を番号に使う。終わった根へ着く本も悪。usage: owntwin36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,re,subprocess,collections,itertools,hashlib
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'
H=f'''struct N {{ k: u8, next: {OP} }}
struct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }}
struct Left {{ d: LifetimeDomain, n: u8 }}
struct Pair {{ r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8, q: ptr<N> }}
'''
AL=['q は z','q は r','q は r（読むだけ）']; NX=['None','Some(z)','Some(r)']
OPS=['r.k=9','q.k=9','L.k=9','r.k=1','n=r.k','n=q.k','n=L.k','q.k=r.k','r.next=q','r.next=None','q.next=r','c なら r.k=9','c なら q.k=9','c なら n=q.k','r を作り直す','なし']
EN=['返す','q も返す','終えて d を返す','c なら早く返す']; US=['n','r.k','q.k','z.k','r.nextの先']
L=[c for c in itertools.product(AL,NX,OPS,OPS,EN,US,(0,1)) if not(c[2]=='なし' and c[3]!='なし') and not(c[4]=='終えて d を返す' and c[5] in('r.k','r.nextの先'))]
def w(v,f,x): return f'loan_read(d) {{ |s| let w = ref_from_ptr(write, {v}, s); store(w@{f}, {x}) }}; '
def g(v,f='k'): return f'loan_read(d) {{ |s| let w = ref_from_ptr(read, {v}, s); read(w@{f}) }}'
def op(o,i):
    o2=o.replace('c なら ','')
    a={'r.k=9':w('r','k','u8(9)'),'q.k=9':w('q','k','u8(9)'),'r.k=1':w('r','k','u8(1)'),'L.k=9':f'let l{i} = {g("r","next")}; match l{i} {{ None => {{ unit }}, Some(h) => {{ {w("h","k","u8(9)")}unit }}, }}; ','n=r.k':f'let t{i} = {g("r")}; loan_write(n) {{ |w| store(w, t{i}) }}; ','n=q.k':f'let t{i} = {g("q")}; loan_write(n) {{ |w| store(w, t{i}) }}; ',
     'n=L.k':f'let l{i} = {g("r","next")}; let t{i} = match l{i} {{ None => {{ u8(1) }}, Some(h) => {{ {g("h")} }}, }}; loan_write(n) {{ |w| store(w, t{i}) }}; ','q.k=r.k':f'let t{i} = {g("r")}; '+w('q','k',f't{i}'),'r.next=q':w('r','next',OP+'::Some(q)'),'r.next=None':w('r','next',OP+'::None'),'q.next=r':w('q','next',OP+'::Some(r)'),
     'r を作り直す':f'let e{i} = loan_exclusive_read(d) {{ |w| destroy(r, w) }}; let r = loan_read(d) {{ |s| initialize(e{i}, N {{ k: u8(1), next: {OP}::None }}, s) }}; ','なし':''}[o2]
    return f'if (c) {{ {a}unit }} else {{ unit }}; ' if o2!=o else a
def text(c):
    al,nx,o1,o2,en,us,deep=c
    a,b=op(o1,1),op(o2,2)
    if 'r を作り直す' in(o1,o2): # 付け直せないので名前を替える
        R=lambda s:re.sub(r'\br\b(?!:)','r5',s)
        if o1=='r を作り直す': a=a.replace('let r =','let r5 ='); b=R(b).replace('let r5 =','let r6 =').replace('destroy(r,','destroy(r5,'); last='r6' if o2=='r を作り直す' else 'r5'
        else: b=b.replace('let r =','let r5 ='); last='r5'
    else: last='r'
    ownr=f'Own {{ r: {last}, a: a, d: d, n: n }}'; RT={'終えて d を返す':'Left','q も返す':'Pair'}.get(en,'Own')
    fin={'返す':ownr,'q も返す':f'Pair {{ r: {last}, a: a, d: d, n: n, q: q }}','終えて d を返す':f'let e9 = loan_exclusive_read(d) {{ |w| destroy({last}, w) }}; deallocate(a, erase_slot<N>(e9)); Left {{ d: d, n: n }}','c なら早く返す':ownr}[en]
    early='if (c) { return Own { r: r, a: a, d: d, n: n }; } else { unit }; ' if en=='c なら早く返す' else ''
    F=f'fn f(o: Own, q: ptr<N>, c: bool) -> {RT} {{ let Own {{ r, a, d, n }} = o; {a}{early}{b}{fin} }}\n'+(f'fn g(o: Own, q: ptr<N>, c: bool) -> {RT} {{ let o2 = f(o, q, c); o2 }}\n' if deep else '')
    fn='g' if deep else 'f'
    link={'None':'','Some(z)':w('r0','next',OP+'::Some(z)').replace('(d)','(d0)'),'Some(r)':w('r0','next',OP+'::Some(r0)').replace('(d)','(d0)')}[nx]
    q0={'q は z':'let q = z; ','q は r':'let q = r0; ','q は r（読むだけ）':'let q = loan_read(d0) { |s| let w = ref_from_ptr(read, r0, s); ptr_from_ref(w) }; '}[al]
    get={'n':'n','r.k':g('r'),'q.k':g('q'),'z.k':g('z'),'r.nextの先':f'{{ let ln = {g("r","next")}; match ln {{ None => {{ u8(1) }}, Some(h) => {{ {g("h")} }}, }} }}'}[us]
    IX=f'let ix = {get}; let ta = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let ans = loan_read(ta) {{ |j| read(element(array_span(j), usize(ix))) }}; '
    end=lambda r,a,d,i:f'let y{i} = loan_exclusive_read({d}) {{ |w| destroy({r}, w) }}; deallocate({a}, erase_slot<N>(y{i})); '
    call=f'{fn}(Own {{ r: r0, a: a0, d: d0, n: u8(1) }}, q, c)'
    if en=='終えて d を返す': body=f'let Left {{ d, n }} = {call}; {IX}{end("z","az","d",1)}finalize_domain(d); ans'
    elif en=='q も返す': body=f'let Pair {{ r, a, d, n, q: q7 }} = {call}; '.replace(', q: q7',', q: q7')+IX.replace('_ptr(read, q,','_ptr(read, q7,')+f'{end("z","az","d",1)}{end("r","a","d",2)}finalize_domain(d); ans'
    else: body=f'let Own {{ r, a, d, n }} = {call}; {IX}{end("z","az","d",1)}{end("r","a","d",2)}finalize_domain(d); ans'
    nd=lambda nm,al,rest,held,own:f'match try_allocate_one<N>() {{ None => {{ {held}u8(0) }}, Some(g_{nm}) => {{ let OneBacking {{ allocation: {al}, raw: w_{nm} }} = g_{nm}; '+('let d0 = lifetime_domain(); ' if own else '')+f'let s_{nm} = into_slot<N>(w_{nm}); let {nm} = loan_read(d0) {{ |t| initialize(s_{nm}, N {{ k: u8(1), next: {OP}::None }}, t) }}; {rest} }}, }}'
    return H+F+'export(c) fn go(c: bool) -> u8 { '+nd('r0','a0',nd('z','az',link+q0+body,end('r0','a0','d0',8)+'finalize_domain(d0); ',0),'',1)+' }\nfn main() -> unit { unit }\n'
class Bad(Exception): pass
def bad(c):
    al,nx,o1,o2,en,us,deep=c
    for C in(0,1):
        K={'r':1,'z':1}; X={'r':{'None':None,'Some(z)':'z','Some(r)':'r'}[nx],'z':None}; cur='r'; n=1; q='z' if al=='q は z' else 'r'; ro=al.endswith('（読むだけ）')
        def chk(v):
            if v not in K: raise Bad
            return v
        try:
            for j,o in enumerate((o1,o2)):
                if j==1 and en=='c なら早く返す' and C: break
                if o.startswith('c なら '):
                    if not C:
                        # 書けない `ptr` で書く文は、来ない腕でも関数ごと断られてよいが、悪とは数えない
                        continue
                    o=o[5:]
                if o in('r.k=9','r.k=1'): K[cur]=int(o[-1])
                elif o=='q.k=9':
                    if ro: raise Bad
                    K[chk(q)]=9
                elif o=='L.k=9':
                    if X[cur]: K[chk(X[cur])]=9
                elif o=='n=r.k': n=K[cur]
                elif o=='n=q.k': n=K[chk(q)]
                elif o=='n=L.k': n=K[chk(X[cur])] if X[cur] else 1
                elif o=='q.k=r.k':
                    if ro: raise Bad
                    K[chk(q)]=K[cur]
                elif o=='r.next=q': X[cur]=q
                elif o=='r.next=None': X[cur]=None
                elif o=='q.next=r':
                    if ro: raise Bad
                    X[chk(q)]=cur
                elif o=='r を作り直す': del K[cur]; X.pop(cur); cur=cur+"'"; K[cur]=1; X[cur]=None
            if en=='終えて d を返す': del K[cur]; X.pop(cur)
            v=n if us=='n' else K[cur] if us=='r.k' else K[chk(q)] if us=='q.k' else K['z'] if us=='z.k' else (K[chk(X[cur])] if X[cur] else 1)
            if v>3: return True
        except Bad: return True
    return False
if __name__=='__main__':
    import ownword36 as O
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
