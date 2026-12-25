# copy_elements の後に古い値の事実が残らないか。乱数の本体を、コンパイラを使わない解釈器（../f2516/interp.py）で全部の入力で動かして答えを決める。
# SEC=秒 python3 copyrand.py 開始 終了 newlangc…   誤受理は !!!。PRINT=1 で例を表示。
import sys,os,random,time,subprocess,collections,copy
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../f2516'))
import interp
from interp import *
from concurrent.futures import ThreadPoolExecutor
class Run2(Run):
    def call(r,f,A,e):
        if f=='copy_elements':
            d,s=r.ev(A[0],e),r.ev(A[1],e)
            if d.n!=s.n: raise Bad('length')
            d.a[d.o:d.o+d.n]=copy.deepcopy(s.a[s.o:s.o+s.n]); return None
        if f=='try_heap_array' and 'R' in r.p.st:
            h=super().call(f,A,e); h[0].a=[{'x':0,'y':0} for _ in h[0].a]; return h
        return copy.deepcopy(super().call(f,A,e)) if f=='read' else super().call(f,A,e)
def verdict(t,inputs):
    p=Parse(t); ran=0
    for a in inputs:
        x=copy.deepcopy(a)
        try: Run2(p).top('f',x); ran+=1
        except Bad as b: return a,str(b)
        except Slow: pass
    return None
U=lambda n:f'usize({n})'
def gen(seed):
    R=random.Random(seed); rec=R.random()<.35; form=R.choice(['span','fixed','fixed','same','heap'] if not rec else ['fixed','same','heap'])
    T='R' if rec else 'usize'; refs=[]; vals=[]; cnt=[0]
    def nm(): cnt[0]+=1; return f'v{cnt[0]}'
    lit=lambda:U(R.choice([0,0,1,2,2,99]))
    val=lambda:(f'R {{ x: {lit()}, y: {lit()} }}' if rec else lit())
    arr=lambda:R.choice(['d','d','u'])
    def sub(a):
        k=R.random()
        if k<.3: return a,4
        m=R.choice([1,2,2,3]); o=R.randrange(5-m); return f'subspan({a}, {U(o)}, {U(m)})',m
    def cp(d='d',u='u',names=None):
        a,b=names or (arr(),arr()); k=R.random()
        if k<.2: return f'copy_elements(subspan({a}, i, {U(2)}), subspan({b}, {U(R.randrange(3))}, {U(2)}));'
        if k<.35: return f'copy_elements(subspan({a}, {U(R.randrange(3))}, n), subspan({b}, {U(R.randrange(3))}, n));'
        if k<.4: return f'copy_elements(subspan({a}, i, n), subspan({b}, n, n));'
        while True:
            x,m=sub(a); y,l=sub(b)
            if m==l: return f'copy_elements({x}, {y});'
    def rd(e): return f'{{ let q = read({e}); q@{R.choice("xy")} }}' if rec else f'read({e})'
    def stmts(k,depth,rs,vs):
        o=''; rs=list(rs); vs=list(vs)
        for _ in range(k):
            z=R.random()
            if z<.2: n=nm(); o+=f'let {n} = element({arr()}, {R.choice([U(R.randrange(4))]*4+["i"])}); '; rs.append(n)
            elif z<.4 and rs: o+=f'store({R.choice(rs)}, {val()}); '
            elif z<.45: o+=f'store(element({arr()}, {U(R.randrange(4))}), {val()}); '
            elif z<.62: o+=cp()+' '
            elif z<.72 and rs: n=nm(); o+=f'let {n} = {rd(R.choice(rs))}; '; vs.append(n)
            elif z<.8 and depth<2: o+=f'if (c) {{ {stmts(R.randrange(1,3),depth+1,rs,vs)[0]}unit }} else {{ {stmts(R.randrange(0,2),depth+1,rs,vs)[0]}unit }}; '
            elif z<.88 and depth<1: n=nm(); o+=f'let {n} = loop ({n}k = usize(0)) {{ {stmts(R.randrange(1,4),2,rs,vs)[0]}if ({n}k < usize(2)) {{ continue({n}k + usize(1)); }} else {{ break {n}k; }} }}; '
            elif z<.94: o+=f'g({arr()}, {arr()}, i, n); '
            if rs and R.random()<.25: o+=use(rs,vs)
        return o,rs,vs
    def use(rs,vs):
        j=R.choice(vs) if vs and R.random()<.3 else rd(R.choice(rs))
        return f'let {nm()} = read(element(s, {j})); '
    b,rs,vs=stmts(R.randrange(4,9),0,[],[])
    if not rs: b+=f'let w = element(d, {U(0)}); '; rs=['w']
    b+=use(rs,vs); g=cp(names=('d','u'))
    G=f'if (i <= usize(2)) {{ if (n <= usize(2)) {{ if (len(s) == usize(3)) {{ if (len(d) == usize(4)) {{ if (len(u) == usize(4)) {{ {b}unit }} else {{ unit }} }} else {{ unit }} }} else {{ unit }} }} else {{ unit }} }} else {{ unit }}'
    H=('struct R { x: usize, y: usize }\n' if rec else '')+f'fn g(d: span<write,{T}>, u: span<write,{T}>, i: usize, n: usize) -> unit {{ if (i <= usize(2)) {{ if (n <= usize(2)) {{ if (len(d) == usize(4)) {{ if (len(u) == usize(4)) {{ {g} unit }} else {{ unit }} }} else {{ unit }} }} else {{ unit }} }} else {{ unit }} }}\n'
    P='s: span<read,u8>, i: usize, n: usize, c: bool'; L=lambda:f'Array<{T},4>{{{", ".join(val() for _ in range(4))}}}'
    if form=='span': body=G; P='d: span<write,usize>, u: span<write,usize>, '+P
    elif form=='fixed': body=f'let a0 = {L()}; let b0 = {L()}; loan_write(a0) {{ |a1| let d = array_span(a1); loan_write(b0) {{ |b1| let u = array_span(b1); {G} }} }}'
    elif form=='same': body=f'let a0 = {L()}; loan_write(a0) {{ |a1| let d = array_span(a1); loan_write(a0) {{ |b1| let u = array_span(b1); {G} }} }}'
    else: body=f'match try_heap_array<{T}>(usize(4)) {{ None => {{ unit }}, Some(h) => {{ let a0 = {L()}; loan_write(h) {{ |a1| let d = array_span(a1); loan_write(a0) {{ |b1| let u = array_span(b1); {G} }} }}; release_heap(h) }}, }}'
    return H+f'fn f({P}) -> unit {{ {body} }}\nfn main() -> unit {{ unit }}\n',form,rec
class DHeap(Heap): pass
def inputs(form):
    o=[]
    for i in (0,1,2,3):
        for n in (0,1,2):
            for c in (0,1):
                s=[1,2,3]; rest=[Span(s,0,3),i,n,c]
                if form=='span':
                    for m in ([0,1,2,3],[2,1,0,0,99,0],[99,98,97,96]):
                        a=list(m)+[5]*8
                        for x,y in((0,0),(0,1),(1,0),(0,6)): o.append([Span(a,x,4),Span(a,y,4)]+rest)
                else: o.append(rest)
    return o
def go(a):
    k,seed=a
    t,form,rec=gen(seed)
    q=[subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=60) for K in k]
    r=['OK' if x.returncode==0 else 'CRASH' if x.returncode<0 or 'P3-INTERNAL' in x.stderr else x.stderr[x.stderr.find('[')+1:x.stderr.find(']')] for x in q]
    v=verdict(t,inputs(form)); 
    if 'OK' in r and v is None:
        for K,x in zip(k,r):
            if x=='OK' and subprocess.run([K,'/dev/stdin'],input=t.replace('fn main() -> unit { unit }',''),capture_output=True,text=True).returncode<0: r.append('GENCRASH')
    return seed,t,form,rec,v,r
if __name__=='__main__':
    if sys.version_info: sys.setrecursionlimit(20000)
    a,b,K=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3:]; t0=time.time(); SEC=float(os.environ.get('SEC','60')); C=[collections.Counter() for _ in K]; last=a
    with ThreadPoolExecutor(4) as ex:
        for lo in range(a,b,64):
            if time.time()-t0>SEC: break
            for seed,t,form,rec,v,r in ex.map(go,[(K,s) for s in range(lo,min(b,lo+64))]):
                last=seed
                for c,x in zip(C,r):
                    c[('good' if v is None else 'bad',x)]+=1
                    if x=='OK' and v is None: c['ok '+form+(' rec' if rec else '')]+=1
                    if x=='CRASH': print('CRASH',seed)
                if v and r[0]=='OK' or 'GENCRASH' in r: print('!!!',seed,form,v[1] if v else r); print(t if os.environ.get('PRINT') else '',end='')
    print('seeds',a,last)
    for k,c in zip(K,C): print(k,c.most_common(16))
