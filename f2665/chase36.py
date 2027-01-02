"""受け取った ptr を2度たどる関数の乱数（#2596 issuecomment-8303696741、PR 2695 で入った誤受理の形）。
替える所（腕、くり返し、呼出し、早い return、2重の腕、match の腕）×替える物（link、数）×後でたどる ptr（同じ、置いた物、その先）×後でする事（書く、読んで返す、次の関数に渡す）。
正解は、2つの条件の4通りを Python でまねて動かして付ける。断る理由は問わない。
usage: chase36.py 種 本数 newlangc…    chase36.py show 種   TRIM=1 で形を小さく"""
import sys,random,subprocess,re,collections,os
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; SM=lambda x:f'{OP}::Some({x})'; S='s: ref<read,LifetimeDomain>'; V='pqo'
T=f'struct N {{ k: u8, next: {OP} }}\n'
AT=lambda o:f'{{ let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t) {{ |zz| read(element(array_span(zz), usize({o}))) }} }}'
CX=['plain','if','if','else','if2','loop','ret','match','known']
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.F=[]
    def k(s): s.n+=1; return s.n
    def path(s): return s.r.choice('ppqqqo'),s.r.choice([0,0,0,1,1,1,2])
    def at(s,pa,leaf):   # 道の先の根で leaf(ptr名) をする。値は unit
        v,d=pa
        if d==0: return leaf(v)
        i=s.k(); return f'let mm{i} = {{ let r{i} = ref_from_ptr(read, {v}, s); read(r{i}@next) }}; match mm{i} {{ None => {{ unit }}, Some(n{i}) => {{ {s.at((f"n{i}",d-1),leaf)}unit }}, }}; '
    def act(s,lv,w=None):
        r=s.r; w=w or r.choice(['link','link','none','num','num','call' if lv else 'link']); i=s.k(); pa=s.path()
        if w=='call':
            g=r.randrange(lv); a=[r.choice(V) for _ in V]; cs=r.choice([0,1]); return f'let cu{i} = f{g}({", ".join(a)}, {"e, c" if cs else "c, e"}, s); ',[('call',g,a,cs)]
        if w=='num': u=r.choice([5,5,2]); return s.at(pa,lambda x:f'{{ let w{i} = ref_from_ptr(write, {x}, s); store(w{i}@k, u8({u})) }}; '),[('num',pa,u)]
        q=None if w=='none' else r.choice(V); return s.at(pa,lambda x:f'{{ let w{i} = ref_from_ptr(write, {x}, s); store(w{i}@next, {OP+"::None" if q is None else SM(q)}) }}; '),[('link',pa,q)]
    def wrap(s,cx,a,ret):
        src,op=a; i=s.k()
        if cx=='plain': return src,op
        if cx=='if': return f'if (c) {{ {src}unit }} else {{ unit }}; ',[('if',0,op,[])]
        if cx=='else': return f'if (c) {{ unit }} else {{ {src}unit }}; ',[('if',0,[],op)]
        if cx=='if2': return f'if (c) {{ if (e) {{ {src}unit }} else {{ unit }}; unit }} else {{ unit }}; ',[('if',0,[('if',1,op,[])],[])]
        if cx=='loop': return f'let l{i} = loop (ix{i} = u8(0)) {{ if (ix{i} < u8(2)) {{ {src}continue(ix{i} + u8(1)); }} else {{ break ix{i}; }} }}; ',op+op
        if cx=='ret': return f'if (c) {{ {src}unit }} else {{ return {ret}; }}; ',[('if',0,op,[('ret',int(ret[3:-1]))])]
        v=s.r.choice(V)
        if cx=='match': return f'let mm{i} = {{ let r{i} = ref_from_ptr(read, {v}, s); read(r{i}@next) }}; match mm{i} {{ None => {{ {src}unit }}, Some(n{i}) => {{ {src}unit }}, }}; ',op
        if cx=='known': return f'{{ let w{i} = ref_from_ptr(read, {v}, s); let z{i} = read(w{i}@k); if (z{i} < u8(4)) {{ {src}unit }} else {{ unit }} }}; ',[('lt',v,op)]
    def fn(s,lv):
        r=s.r; src=''; op=[]; ret=f'u8({r.choice([1,2])})'
        for j in range(r.choice([1,2,2,3])):
            a,o=s.wrap(r.choice(CX) if j==0 or r.random()<.35 else 'plain',s.act(lv),ret); src+=a; op+=o
        end=r.choice(['const','read','read','read'])
        if end=='read':
            pa=(r.choice('ppqqqo'),r.choice([0,1,1])); i=s.k()
            if pa[1]==0: src+=f'let v9 = {{ let r{i} = ref_from_ptr(read, {pa[0]}, s); read(r{i}@k) }}; v9 '
            else: src+=f'let mm{i} = {{ let r{i} = ref_from_ptr(read, {pa[0]}, s); read(r{i}@next) }}; match mm{i} {{ None => {{ u8(1) }}, Some(n{i}) => {{ let q{i} = ref_from_ptr(read, n{i}, s); read(q{i}@k) }}, }} '
            op.append(('read',pa))
        else: src+='u8(1) '; op.append(('ret',1))
        s.F.append((f'fn f{lv}(p: ptr<N>, q: ptr<N>, o: ptr<N>, c: bool, e: bool, {S}) -> u8 {{ {src}}}\n',op))
def go_(H,pa,E):
    x=E[pa[0]]
    for _ in range(pa[1]):
        x=H[x]['n']
        if x is None: return None
    return x
class Ret(Exception): pass
def run(F,ops,H,E,c):
    for o in ops:
        if o[0]=='num':
            x=go_(H,o[1],E)
            if x: H[x]['k']=o[2]
        elif o[0]=='link':
            x=go_(H,o[1],E)
            if x: H[x]['n']=None if o[2] is None else E[o[2]]
        elif o[0]=='if': run(F,o[2] if c[o[1]] else o[3],H,E,c)
        elif o[0]=='lt':
            if H[E[o[1]]]['k']<4: run(F,o[2],H,E,c)
        elif o[0]=='call': call(F,o[1],H,{v:E[a] for v,a in zip(V,o[2])},(c[1],c[0]) if o[3] else c)
        elif o[0]=='ret': raise Ret(o[1])
        elif o[0]=='read': x=go_(H,o[1],E); raise Ret(H[x]['k'] if x else 1)
def call(F,g,H,E,c):
    try: run(F,F[g][1],H,E,c)
    except Ret as r: return r.args[0]
def prog(seed):
    g=G(seed); r=g.r; lv=r.choice([1,1,2])
    for i in range(lv): g.fn(i)
    X='xyz'; ini={x:r.choice([None,None]+[y for y in X]) for x in X}; args=[r.choice(X) for _ in V] if r.random()<.3 else r.sample(X,3)
    src=''; fin=''; cl=''; acts=[]
    for j,x in enumerate(X):
        cl+=f'match try_allocate_one<N>() {{ None => {{ {"".join(f"let e{y} = loan_exclusive_read(d) {{ |w| destroy({y}, w) }}; deallocate({y}a, erase_slot<N>(e{y})); " for y in X[:j])}finalize_domain(d); u8(0) }}, Some(g{x}) => {{ let OneBacking {{ allocation: {x}a, raw: {x}w }} = g{x}; let {x}i = into_slot<N>({x}w); let {x} = loan_read(d) {{ |s| initialize({x}i, N {{ k: u8(1), next: {OP}::None }}, s) }}; '
        fin+=f'let e{x} = loan_exclusive_read(d) {{ |w| destroy({x}, w) }}; deallocate({x}a, erase_slot<N>(e{x})); '
    for x,y in ini.items():
        if y: src+=f'loan_read(d) {{ |s| let w = ref_from_ptr(write, {x}, s); store(w@next, {SM(y)}) }}; '
    for j in range(r.choice([1,1,2])):
        g_=r.randrange(lv) if j else lv-1; sw=r.choice([0,0,1]); a=args if not j else [r.choice(X) for _ in V]; acts.append(('call',g_,a,sw,j)); src+=f'let v{j} = loan_read(d) {{ |s| f{g_}({", ".join(a)}, {"e, c" if sw else "c, e"}, s) }}; '
    ob=r.choice(['k','k','k','ret','ret','next']); x=r.choice(X); acts.append(('ob',ob,x))
    if ob=='k': src+=f'let v = loan_read(d) {{ |s| let w = ref_from_ptr(read, {x}, s); read(w@k) }}; '
    elif ob=='ret': src+='let v = v0; '
    else: src+=f'let v = loan_read(d) {{ |s| let w = ref_from_ptr(read, {x}, s); match read(w@next) {{ None => {{ u8(1) }}, Some(h) => {{ let w2 = ref_from_ptr(read, h, s); read(w2@k) }}, }} }}; '
    text=T+''.join(f for f,_ in g.F)+f'export(c) fn go(c: bool, e: bool) -> u8 {{ let d = lifetime_domain(); {cl}{src}let b = {AT("v")}; {fin}finalize_domain(d); b '+'}, } '*3+'}\nfn main() -> unit { unit }\n'
    bad=False
    for c in((0,0),(0,1),(1,0),(1,1)):
        H={x:dict(k=1,n=ini[x]) for x in X}; R={}
        for a in acts:
            if a[0]=='call': R[a[4]]=call(g.F,a[1],H,dict(zip(V,a[2])),(c[1],c[0]) if a[3] else c)
            else:
                v=H[a[2]]['k'] if a[1]=='k' else R[0] if a[1]=='ret' else (H[H[a[2]]['n']]['k'] if H[a[2]]['n'] else 1)
                bad|=v>3
    return text,bad
if __name__=='__main__':
    if sys.argv[1]=='show': x=prog(int(sys.argv[2])); print('# 悪' if x[1] else '# 良'); print(x[0]); sys.exit()
    Sd,N=int(sys.argv[1]),int(sys.argv[2]); X=[prog(Sd+i) for i in range(N)]; b=None
    def one(K,x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[0],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in sys.argv[3:]:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x),X))
        print(K,dict(collections.Counter(('悪' if x[1] else '良',m or '受理') for x,(r,m) in zip(X,R)).most_common(9)))
        if b: print('  基準より 失う',sum(1 for u,w in zip(b,R) if u[0]==0 and w[0]),'新しい',sum(1 for u,w in zip(b,R) if u[0] and w[0]==0), '失う良',[Sd+i for i,(u,w) in enumerate(zip(b,R)) if u[0]==0 and w[0] and not X[i][1]][:12])
        b=b or R; h=[Sd+i for i,(x,(r,m)) in enumerate(zip(X,R)) if r==0 and x[1]]; print('  !!! 誤受理',len(h),h[:12])
