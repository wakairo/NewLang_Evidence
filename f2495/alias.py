# Random bodies over overlapping span parameters. Python decides; accepted programs also run under ASan.
# SEC= J= NAT=1 python3 alias.py start end newlangc
import sys,os,random,time,subprocess,collections,tempfile
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
class Ret(Exception): pass
N=6
class Sp:   # a view of one list
    def __init__(s,arr,st,n): s.a,s.st,s.n=arr,st,n
class G:
    def __init__(g,r): g.r=r; g.k=0; g.h=[]
    def new(g,p='v'): g.k+=1; return f'{p}{g.k}'
    def num(g,vs,hi=.45):
        if vs and g.r.random()<.35: v=g.r.choice(vs); return v,lambda e:e[v]
        k=99 if g.r.random()<hi else g.r.randrange(4); return f'usize({k})',lambda e:k
    def at(g,X,vs):   # index text, guard text, position
        i=g.num(vs+['i','j'],0); x=g.r.choice(X); y=x if g.r.random()<.96 else g.r.choice(X)
        return x,i,f'{i[0]} < len({y})',lambda e:i[1](e)<e[y].n
    def stmts(g,X,E,R,O,vs,d,n):
        T=[];F=[];vs=list(vs)
        for _ in range(n):
            t,f,v=g.st(X,E,R,O,vs,d); T.append(t);F.append(f)
            if v: vs.append(v)
        def run(e):
            for f in F: f(e)
        return ' '.join(T),run,vs
    def st(g,X,E,R,O,vs,d):
        t=g.r.random(); r=g.r
        def rd(e,x,i):
            s=e[x]
            if not 0<=i<s.n: raise Bad
            return s.a[s.st+i]
        def wr(e,x,i,v):
            s=e[x]
            if not 0<=i<s.n: raise Bad
            s.a[s.st+i]=v
        W=[x for x in X if x!='q']   # q is a read span
        if t<.24 and W:
            x,i,c,cf=g.at(W,vs); v=g.num(vs)
            def f(e):
                if cf(e): wr(e,x,i[1](e),v[1](e))
            return f'if ({c}) {{ store(element({x}, {i[0]}), {v[0]}) }} else {{ unit }};',f,None
        if t<.34 and E: v=g.num(vs); p=r.choice(E); return f'store({p}, {v[0]});',lambda e:wr(e,p,0,v[1](e)),None
        if t<.42 and R:
            k=r.randrange(N); v=g.num(vs); return f'store(element(array_span(r), usize({k})), {v[0]});',lambda e:wr(e,'r',k,v[1](e)),None
        if t<.5 and E: n=g.new(); p=r.choice(E); return f'let {n} = read({p});',lambda e:e.__setitem__(n,rd(e,p,0)),n
        if t<.57 and R: n=g.new(); k=r.randrange(N); return f'let {n} = read(element(array_span(r), usize({k})));',lambda e:e.__setitem__(n,rd(e,'r',k)),n
        if t<.67 and X:
            x,i,c,cf=g.at(X,vs); n=g.new(); return f'let {n} = if ({c}) {{ read(element({x}, {i[0]})) }} else {{ usize(0) }};',lambda e:e.__setitem__(n,rd(e,x,i[1](e)) if cf(e) else 0),n
        if t<.74 and O and d:
            w=g.new('w'); b,f1,_=g.stmts(X+[w,w],E,R,[],vs,d-1,2)
            def f(e):
                if e['o'] is not None: f1({**e,w:e['o']})
            return f'match o {{ None => {{ unit }}, Some({w}) => {{ {b} unit }}, }};',f,None
        if t<.80 and d and X:
            i=g.new('l'); x=r.choice(X); b,f1,_=g.stmts(X,E,R,[],vs+[i],0,1)
            def f(e):
                for q in range(e[x].n): f1({**e,i:q})
            return f'loop ({i} = usize(0)) {{ if ({i} < len({x})) {{ {b} continue({i} + usize(1)); }} else {{ break unit; }} }};',f,None
        if t<.86 and d and W and len(g.h)<2:
            m=len(g.h); g.h.append(None); xs=[r.choice(W),r.choice(X)]; e1=r.choice(E) if E else None
            if not e1: g.h.pop(); return 'let zz = usize(0);'.replace('zz',g.new('z')),lambda e:None,None
            b,f1,_=g.stmts(['x','q'],['e'],False,[],[],0,r.choice([1,2,3])); g.h[m]=f'fn h{m}(e: ref<write,usize>, x: span<write,usize>, q: span<read,usize>, i: usize, j: usize) -> unit {{ {b} unit }}'
            return f'h{m}({e1}, {xs[0]}, {xs[1]}, i, j);',lambda e:f1({'e':e[e1],'x':e[xs[0]],'q':e[xs[1]],'i':e['i'],'j':e['j']}),None
        if t<.92 and d and X:
            c=r.choice(X); k=r.randrange(1,4); b,f1,_=g.stmts(X,E,R,O,vs,d-1,2)
            s=g.new('s'); b,f1,_=g.stmts(X+([s] if c!='q' else []),E,R,O,vs,d-1,2)
            def f(e):
                if e[c].n>=k: f1({**e,s:Sp(e[c].a,e[c].st+k,e[c].n-k)})
            ln=g.new('n'); return f'let {ln} = len({c}); if (usize({k}) <= {ln}) {{ let {s} = subspan({c}, usize({k}), {ln} - usize({k})); {b} unit }} else {{ unit }};',f,None
        if 0:
            v=r.choice(vs)
            def f(e):
                if e[v]>=4: raise Bad
            return f'see(read(element(array_span(t), {v})));',f,None
        return 'unit;' if 0 else f'let {g.new("z")} = usize(0);',lambda e:None,None
    def sink(g,X,E,R,O):   # write a known number, let others write, read it back as an index
        r=g.r; v=g.new(); k=r.randrange(4); hz=r.random()<.5
        if E and (r.random()<.55 or not R):
            p=r.choice(E); a,b,rf=f'store({p}, usize({k}));',f'read({p})',lambda e:(e[p].a,e[p].st)
        else:
            m=r.randrange(N); a,b,rf=f'store(element(array_span(r), usize({m})), usize({k}));',f'read(element(array_span(r), usize({m})))',lambda e:(e['r'].a,m)
        t,f,_=g.stmts(X,E if r.random()<.3 else [],R and r.random()<.3,O,[],2,r.randint(1,2))
        def run(e):
            A,q=rf(e); A[q]=k; f(e); A,q=rf(e)
            if A[q]>=4: raise Bad
        return f'{a} {t} let {v} = {b}; see(read(element(array_span(t), {v})));',run
def gen(seed):
    r=random.Random(seed); g=G(r)
    useo=r.random()<.5; X=['x','y','q']; E=[] if useo else ['e']; O=['o'] if useo else []
    b0,f0,_=g.stmts(X,E,True,O,[],2,r.randint(0,3)); ss=[g.sink(X,E,True,O) for _ in range(r.randint(1,2))]
    b=b0+' '+' '.join(x[0] for x in ss)
    def f(e):
        f0(e)
        for x in ss: x[1](e)
    p='r: ref<write,Array<usize,6>>, '+('o: Option<span<write,usize>>' if useo else 'e: ref<write,usize>')+', x: span<write,usize>, y: span<write,usize>, q: span<read,usize>, i: usize, j: usize, t: ref<read,Array<u8,4>>'
    calls=[]; bad=False; exp=[]
    for c in range(3):
        A=[[r.randrange(4) for _ in range(N)] for _ in range(2)]
        if c==0: share=r.random()
        def arr(): return 0 if r.random()<share*.6 else 1
        def view():
            a=arr(); st=r.randrange(N+1); n=r.randrange(N-st+1); return a,st,(N-st if r.random()<.5 else n)
        ra=0; ea,ek=arr(),r.randrange(N); vx,vy,vq,vo=view(),view(),view(),(view() if r.random()<.7 else None); i,j=r.randrange(5),r.randrange(5)
        nm='pz'; txt=lambda v:f'subspan(array_span({nm[v[0]]}), usize({v[1]}), usize({v[2]}))'
        lit=lambda L:'Array<usize,6>{'+','.join(f'usize({x})' for x in L)+'}'
        calls.append(f'let a{c} = {lit(A[0])}; let b{c} = {lit(A[1])}; loan_read(u) {{ |t| loan_write(a{c}) {{ |p| loan_write(b{c}) {{ |z| g(p, '+((f'Option<span<write,usize>>::Some({txt(vo)})' if vo else 'Option<span<write,usize>>::None') if useo else f'element(array_span({nm[ea]}), usize({ek}))')+f', {txt(vx)}, {txt(vy)}, {txt(vq)}, usize({i}), usize({j}), t) }} }} }};')
        S=lambda v:Sp(A[v[0]],v[1],v[2])
        try: f({'r':Sp(A[0],0,N),'e':Sp(A[ea],ek,1),'x':S(vx),'y':S(vy),'q':S(vq),'o':S(vo) if vo else None,'i':i,'j':j})
        except Bad: bad=True
        if not bad: calls.append(' '.join(f'assert(a{c}[usize({k})] == usize({A[0][k]}));' for k in ()) + f' loan_read(a{c}) {{ |p| loan_read(b{c}) {{ |z| same(p, {lit(A[0])}); same(z, {lit(A[1])}) }} }};')
    same='fn same(a: ref<read,Array<usize,6>>, b: Array<usize,6>) -> unit { loan_read(b) { |c| '+' '.join(f'let p{k} = read(element(array_span(a), usize({k}))); let q{k} = read(element(array_span(c), usize({k}))); assert(p{k} == q{k});' for k in range(N))+' unit } }'
    return 'fn see(x: u8) -> unit { unit }\n'+same+'\n'+'\n'.join(g.h)+f'\nfn g({p}) -> unit {{\n {b}\n unit }}\nfn main() -> unit {{ let u = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}};\n '+'\n '.join(calls)+'\n unit }\n',bad
def run(cc,s,nat):
    src,bad=gen(s); d=tempfile.mkdtemp(dir='/tmp/w/r'); p=d+'/x.nl'; open(p,'w').write(src)
    try:
        q=subprocess.run([cc,'--check',p],capture_output=True,text=True); t=q.stdout+q.stderr
        if q.returncode<0 or 'Sanitizer' in t: return s,bad,'CRASH'
        if q.returncode: return s,bad,t[t.find('[')+1:t.find(']')]
        if bad or not nat: return s,bad,'OK'
        q=subprocess.run([cc,'--emit-c17-to',d+'/x.c',p],capture_output=True,text=True)
        if q.returncode: return s,bad,'EMIT '+(q.stderr[q.stderr.find('['):][:40])
        q=subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined',d+'/x.c','-o',d+'/x'],capture_output=True,text=True)
        if q.returncode: return s,bad,'CCFAIL'
        q=subprocess.run([d+'/x'],capture_output=True,text=True); return s,bad,'OK native' if q.returncode==0 else 'NATIVE DIFFERS'
    finally: subprocess.run(['rm','-rf',d])
if __name__=='__main__':
    a,b,cc=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if b==a+1: print(*gen(a)); print(run(cc,a,1)); sys.exit()
    t0=time.time(); lim=float(os.environ.get('SEC','60')); nat=os.environ.get('NAT')
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex: R=[x for x in ex.map(lambda s:run(cc,s,nat) if time.time()-t0<lim else None,range(a,b)) if x]
    print('ran',len(R))
    for (k,v),m in collections.Counter((k,v) for _,k,v in R).most_common(): print('  ',m,'bad' if k else 'good',v,[s for s,x,y in R if (x,y)==(k,v)][:3])
    print('FALSEACCEPT',[s for s,k,v in R if k and v=='OK'][:10])
