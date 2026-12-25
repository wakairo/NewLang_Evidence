# HeapArray の乱数。言語の木を作り、Pythonで全部の入力を実行して、漏れ・二重解放・使用後・範囲外を決める。コンパイラは使わない。
# SEC= J= NAT=1 python3 heaprand.py 開始 終了 newlangc      終了=開始+1 で例を表示
# 持ち主は番号で追う。式の途中で return／break する形、腕で行き先が違う形、束・Option・関数を通す形を混ぜる。
import sys,os,random,time,subprocess,itertools,collections,tempfile
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Cont(Exception): pass
TOP='''struct T { d: HeapArray<u8>, u: usize }
struct W { p: HeapArray<u8>, q: HeapArray<u8> }
fn see(x: u8) -> unit { unit }
fn rel(b: HeapArray<u8>, k: usize) -> unit { release_heap(b); unit }
fn idh(b: HeapArray<u8>, k: usize) -> HeapArray<u8> { b }
fn mkt(b: HeapArray<u8>, k: usize) -> T { T { d: b, u: k } }
fn mkw(p: HeapArray<u8>, q: HeapArray<u8>) -> W { W { p: p, q: q } }
fn swp(w: W) -> W { let W { p, q } = w; W { p: q, q: p } }
fn opt(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn sum(s: span<read,u8>, k: usize) -> usize { if (k < len(s)) { usize(read(element(s, k))) } else { usize(0) } }
fn put(t: ref<write,T>, k: usize) -> unit { let s = array_span(t@d); if (k < len(s)) { store(element(s, k), u8(7)) } else { unit }; store(t@u, k); unit }
'''
# run-time state: heap[id]=length or None after release; env: name -> ('h',id) ('t',id,u) ('w',id,id) ('n',int)
class S:
    def __init__(s,fail): s.heap=[]; s.fail=fail; s.hold=[]; s.mid=False; s.obs=[]
    def new(s,n):
        s.fail-=1
        if n and s.fail==0: return None
        s.heap.append(n); return len(s.heap)-1
    def free(s,i):
        if s.heap[i] is None: raise Bad('double')
        s.heap[i]=None
class G:
    def __init__(g,r): g.r=r; g.k=0
    def nm(g,p): g.k+=1; return p+str(g.k)
    # env at generation: dict name->type; consumed names removed. A mistake rate keeps bad programs near good ones.
    def num(g,V):
        c=[v for v,t in V.items() if t=='n']; x=g.r.choice(c); return x,lambda e,s:e[x][1]
    def leave(g,V,loop):   # leaves from the middle of an expression
        k=g.r.choice(['return','return','break'] if loop else ['return']); own=[v for v,t in V.items() if t in 'htw' and v not in g.outer] if k!='return' else [v for v,t in V.items() if t in 'htw']
        tx='';fs=[]
        for v in own:
            if g.r.random()<g.slip: continue
            a,f=g.end(v,V[v]); tx+=a+'; '; fs.append(f)
        names=[v for v,t in V.items() if t in 'htw']
        def f(e,s):
            for h in fs: h(e,s)
            held={x for v in names for x in e[v][1:3 if e[v][0]=='w' else 2]}
            if any(x is not None and j not in held for j,x in enumerate(s.heap)): s.mid=True
            raise Ret() if k=='return' else Brk()
        return tx+f'{k} unit;',f
    def end(g,v,t):
        if t=='h': return f'release_heap({v})',lambda e,s:s.free(e[v][1])
        a,b=('d','u') if t=='t' else ('p','q'); x,y=g.nm('z'),g.nm('z')
        if t=='t': return f'{{ let T {{ d: {x}, u: {y} }} = {v}; release_heap({x}); unit }}',lambda e,s:s.free(e[v][1])
        return f'{{ let W {{ p: {x}, q: {y} }} = {v}; release_heap({x}); release_heap({y}); unit }}',lambda e,s:(s.free(e[v][1]),s.free(e[v][2]))
    def side(g,V,loop):   # a number operand, sometimes with an exit in it
        x,fx=g.num(V)
        if g.r.random()<.55: return x,fx
        c=g.r.choice('cd'); t,f=g.leave(V,loop); y,fy=g.num(V); 
        def h(e,s):
            if e[c][1]: f(e,s)
            return fy(e,s)
        return f'if ({c}) {{ {t} }} else {{ {y} }}',h
    def own(g,V,loop,d=0):   # an expression of type HeapArray; takes names out of V
        r=g.r; have=[v for v,t in V.items() if t=='h']; t=r.random()
        if have and t<.55:
            v=r.choice(have); del V[v]; return v,lambda e,s:e[v][1]
        if t<.72 or d>1:
            n,fn=g.num(V); l,fl=g.leave(V,loop); k=g.nm('k'); src=r.choice(['try_heap_array<u8>','opt'])
            def f(e,s):
                i=s.new(fn(e,s))
                if i is None: fl(e,s)
                return i
            return f'match {src}({n}) {{ None => {{ {l} }}, Some({k}) => {{ {k} }}, }}',f
        if t<.84:
            a,fa=g.own(V,loop,d+1); hid=g.r.random(); b,fb=g.side(V,loop)
            return f'idh({a}, {b})',lambda e,s:g.hold(s,fa(e,s),lambda:fb(e,s))
        c=r.choice('cd'); V1,V2=dict(V),dict(V); a,fa=g.own(V1,loop,d+1); b,fb=g.own(V2,loop,d+1); ta=tb=''; ea=[];eb=[]
        for v in list(V):
            if (v in V1)!=(v in V2) and r.random()>=g.slip:
                if v in V1: q,h=g.end(v,V[v]); ta+=q+'; '; ea.append(h); del V1[v]
                else: q,h=g.end(v,V[v]); tb+=q+'; '; eb.append(h); del V2[v]
        for v in list(V):
            if v not in V1 or v not in V2: del V[v]
        def f(e,s):
            for h in (ea if e[c][1] else eb): h(e,s)
            return (fa if e[c][1] else fb)(e,s)
        return f'if ({c}) {{ {ta}{a} }} else {{ {tb}{b} }}',f
    def hold(g,s,i,k): k(); return i
    def stmts(g,V,n,loop,d):
        L=[];F=[]
        for _ in range(n):
            t,f=g.st(V,loop,d); L.append(t);F.append(f)
        return '\n '.join(L),F
    def st(g,V,loop,d):
        r=g.r; t=r.random(); hs=[v for v,q in V.items() if q=='h']; ts=[v for v,q in V.items() if q=='t']; ws=[v for v,q in V.items() if q=='w']
        if t<.2 or not(hs or ts or ws):
            a,f=g.own(V,loop); v=g.nm('h'); V[v]='h'; return f'let {v} = {a};',lambda e,s:e.__setitem__(v,('h',f(e,s)))
        if t<.32:
            a,f=g.own(V,loop); b,h=g.side(V,loop); v=g.nm('t'); V[v]='t'; w=r.random()<.5
            return (f'let {v} = T {{ d: {a}, u: {b} }};' if w else f'let {v} = mkt({a}, {b});'),lambda e,s:e.__setitem__(v,(lambda i:('t',i,h(e,s)))(f(e,s)))
        if t<.42:
            a,f=g.own(V,loop); b,h=g.own(V,loop); v=g.nm('w'); V[v]='w'; w=r.random()<.5
            return (f'let {v} = W {{ p: {a}, q: {b} }};' if w else f'let {v} = mkw({a}, {b});'),lambda e,s:e.__setitem__(v,(lambda i:('w',i,h(e,s)))(f(e,s)))
        if t<.5:
            a,f=g.own(V,loop); b,h=g.side(V,loop)
            return f'rel({a}, {b});',lambda e,s:(lambda i:(h(e,s),s.free(i)))(f(e,s))
        if t<.58 and ts:
            v=r.choice(ts); del V[v]; a,b=g.nm('h'),g.nm('n'); V[a]='h'; V[b]='n'
            def f(e,s): _,i,u=e[v]; e[a]=('h',i); e[b]=('n',u)
            return f'let T {{ d: {a}, u: {b} }} = {v};',f
        if t<.66 and ws:
            v=r.choice(ws); del V[v]; a,b=g.nm('h'),g.nm('h'); V[a]=V[b]='h'; z=r.random()<.3
            def f(e,s): _,i,j=e[v]; i,j=(j,i) if z else (i,j); e[a]=('h',i); e[b]=('h',j)
            return f'let W {{ p: {a}, q: {b} }} = {"swp("+v+")" if z else v};',f
        if t<.84 and hs+ts+ws:   # read with some bound
            v=r.choice(hs+ts+ws); q=V[v]; fld={'h':'','t':'@d','w':r.choice(['@p','@q'])}[q]; ix=2 if fld=='@q' else 1; i,fi=g.num(V); c=r.random(); m=r.choice(['len','len','num','sum','put' if q=='t' else 'len'])
            if m=='sum':
                x=g.nm('n'); V[x]='n'; return f'let {x} = loan_read({v}) {{ |r| sum(array_span(r{fld}), {i}) }};',lambda e,s:(g.live(s,e[v][ix]),e.__setitem__(x,('n',g.get(s,e[v][ix],fi(e,s)))))
            if m=='put': return f'loan_write({v}) {{ |r| put(r, {i}) }};',lambda e,s:g.put(e,s,v,fi(e,s))
            b,fb=(None,None) if m=='len' else g.num(V)
            def f(e,s):
                n=g.live(s,e[v][ix]); k=fi(e,s)
                if k<(n if m=='len' else fb(e,s)) and k>=n: raise Bad('bounds')
            return f'loan_read({v}) {{ |r| let s = array_span(r{fld}); if ({i} < {"len(s)" if m=="len" else b}) {{ see(read(element(s, {i}))) }} else {{ unit }} }};',f
        if t<.92 and d<2:
            c=r.choice('cd'); V1,V2=dict(V),dict(V); n0=set(V); a,fa=g.stmts(V1,r.randint(0,2),loop,d+1); b,fb=g.stmts(V2,r.randint(0,2),loop,d+1); A=[a];B=[b]
            for U,Z,O,Fz in ((V1,A,V2,fa),(V2,B,V1,fb)):
                for v in list(U):
                    if U[v]!='n' and (v not in n0 or v not in O) and r.random()>=g.slip: q,h=g.end(v,U[v]); Z.append(q+';'); Fz.append(h); del U[v]
            for v in list(V):
                if v not in V1 or v not in V2: del V[v]
            def f(e,s):
                for h in (fa if e[c][1] else fb): h(e,s)
            return f'if ({c}) {{ {" ".join(A)} unit }} else {{ {" ".join(B)} unit }};',f
        if d<2 and not loop:
            j=g.nm('j'); U=dict(V); keep=set(V); old=g.outer; g.outer=set(V); U[j]='n'
            inner={v:q for v,q in U.items() if q=='n' or r.random()<.2}; a,fs=g.stmts(inner,r.randint(1,2),True,d+1); T=[a]
            for v in list(inner):
                if inner[v]!='n' and v not in keep and r.random()>=g.slip: q,h=g.end(v,inner[v]); T.append(q+';'); fs.append(h)
            g.outer=old
            def f(e,s):
                n=0
                while True:
                    e[j]=('n',n)
                    b0=set(x[1] for x in e.values() if x[0]!='n')
                    try:
                        for h in fs: h(e,s)
                    except Brk: return
                    if n<e['i'][1]: n+=1
                    else: return
            return f'loop ({j} = usize(0)) {{ {" ".join(T)} if ({j} < i) {{ if ({j} < usize(9)) {{ continue({j} + usize(1)); }} else {{ break unit; }} }} else {{ break unit; }} }};',f
        v=r.choice(hs+ts+ws); q,h=g.end(v,V[v]); del V[v]; return q+';',h
    def live(g,s,i):
        if s.heap[i] is None: raise Bad('use after release')
        return s.heap[i]
    def get(g,s,i,k): return s.val.get((i,k),0) if k<s.heap[i] else 0
    def put(g,e,s,v,k):
        _,i,u=e[v]; n=g.live(s,i)
        if k<n: s.val[i,k]=7
        e[v]=('t',i,k)
def gen(seed):
    r=random.Random(seed); g=G(r); g.outer=set(); g.slip=r.choice([0,0,.08,.2]); V=dict(n='n',m='n',i='n'); a,F=g.stmts(V,r.randint(2,5),False,0); T=[a]
    for v in [v for v in V if V[v]!='n']:
        if r.random()>=g.slip/2: q,h=g.end(v,V[v]); T.append(q+';'); F.append(h)
    src=TOP+'fn f(n: usize, m: usize, i: usize, c: bool, d: bool) -> unit {\n '+'\n '.join(T)+'\n unit\n}\nfn main() -> unit { '
    cases=[(n,m,i,c,d) for n,m,i in ((3,1,2),(1,3,1),(0,2,0),(2,0,1)) for c in (0,1) for d in (0,1)]; bad=None; b=lambda x:'true' if x else 'false'
    src+='; '.join(f'f(usize({n}), usize({m}), usize({i}), {b(c)}, {b(d)})' for n,m,i,c,d in cases)+'; unit }\n'
    natbad=False
    for q in cases:
        for fail in range(0,9):
            s=S(fail); s.val={}; e=dict(zip('nmi',(('n',x) for x in q[:3]))); e['c']=('b',q[3]); e['d']=('b',q[4])
            try:
                try:
                    for h in F: h(e,s)
                except (Ret): pass
                if any(x for x in s.heap if x is not None) or any(x==0 for x in s.heap if x is not None): raise Bad('leak-mid' if s.mid else 'leak')
            except Bad as x:
                bad=bad or (str(x),q,fail); natbad|=fail==0
    return src,bad,natbad
def chk(k,s):
    q=subprocess.run([k,'--check','/dev/stdin'],input=s.encode(),capture_output=True,timeout=60); t=(q.stdout+q.stderr).decode(errors='replace')
    return 'OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'internal' in t or 'Sanitizer' in t else t[t.find('[')+1:t.find(']')]
def nat(k,s):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.nl','w').write(s)
        q=subprocess.run([k,'--emit-c17-to',d+'/x.c',d+'/x.nl'],capture_output=True,text=True)
        if q.returncode: return 'EMIT '+q.stderr[-160:].strip()
        if subprocess.run(['gcc-14','-std=c17','-O0','-Wall','-Werror','-Wno-unused','-fsanitize=address,undefined',d+'/x.c','-o',d+'/x'],capture_output=True).returncode: return 'CCFAIL'
        z=subprocess.run([d+'/x'],capture_output=True,text=True); return 'run' if z.returncode==0 else 'RUNBAD '+z.stderr[-200:]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); k=sys.argv[3]; t0=time.time(); lim=float(os.environ.get('SEC','50'))
    if b==a+1: x=gen(a); print(x[0],x[1:],chk(k,x[0]),nat(k,x[0])); sys.exit()
    def one(s):
        if time.time()-t0>lim: return None
        x=gen(s); v=chk(k,x[0]); return s,x[1][0] if x[1] else 'good',v,nat(k,x[0]) if v=='OK' and os.environ.get('NAT') else '',len(x[0]),x[1]
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex: R=[x for x in ex.map(one,range(a,b)) if x]
    print('ran',len(R),collections.Counter(x[1] for x in R))
    for (p,v),m in collections.Counter((x[1],x[2]) for x in R).most_common(40): print('  ',m,p,v,[x[0] for x in sorted(R,key=lambda x:x[4]) if (x[1],x[2])==(p,v)][:2])
    print('FALSEACCEPT',[(x[0],x[5]) for x in sorted(R,key=lambda x:x[4]) if x[1]!='good' and x[2]=='OK'][:12])
    print('NATIVE',collections.Counter(x[3][:40] for x in R),[x[0] for x in R if x[1]=='good' and x[3] not in('','run')][:8])
