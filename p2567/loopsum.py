"""loopsum.py NEWLANGC SEED N [BASE]: random functions over 8-bit integers with a loop, quotients and products.
Every accepted function runs in a model on boundary inputs; an operation without a value there is a false acceptance."""
import random,subprocess,sys,re,collections,itertools
from concurrent.futures import ProcessPoolExecutor
class Bad(Exception): pass
class Ret(Exception): pass
OPS={'<':lambda a,b:a<b,'<=':lambda a,b:a<=b,'>':lambda a,b:a>b,'>=':lambda a,b:a>=b,'==':lambda a,b:a==b,'!=':lambda a,b:a!=b}
def make(seed):
    R=random.Random(seed); ty=R.choice(['i8','u8']); lo,hi=(-128,127) if ty=='i8' else (0,255); n=[0]
    def fresh(): n[0]+=1; return f't{n[0]}'
    def const():
        k=R.choice([0,1,1,2,3,4,5,8,10,16,60,100,hi]+([-1,-1,-2,-5,-10,-100,-128] if lo else [])); return k
    def atom(V,p=.35):
        if R.random()<p or not V: k=const(); return f'{ty}({k})',lambda e,k=k:k
        v=R.choice(V); return v,lambda e,v=v:e[v]
    def cond(V):
        x=R.choice(V); y,g=atom(V); o=R.choice(['<','<=','>','>=','<','>','==','!=']); return f'{x} {o} {y}',lambda e:OPS[o](e[x],g(e))
    def test(V):
        a,f=cond(V)
        if R.random()<.55: return a,f
        b,g=cond(V)
        return (f'{a} || {b}',lambda e:f(e) or g(e)) if R.random()<.5 else (f'{a} && {b}',lambda e:f(e) and g(e))
    def apply(o,x,y):
        if o in '/%':
            if y==0: raise Bad
            q=abs(x)//abs(y)*(1 if (x<0)==(y<0) else -1); z=q if o=='/' else x-q*y
            if o=='%': return z
        else: z=x+y if o=='+' else x-y if o=='-' else x*y
        if not lo<=z<=hi: raise Bad
        return z
    def step(V,o=None):
        o=o or R.choice('++--**/%'); x,f=atom(V,.15); y,g=atom(V); t=fresh(); V.append(t)
        def run(e): e[t]=apply(o,f(e),g(e))
        return f'let {t} = {x} {o} {y}; ',run
    def guard(V):
        s,f=test(V); r,g=atom(V)
        def run(e):
            if f(e): raise Ret
        return f'if ({s}) {{ return {r}; }} else {{ unit }}; ',run
    def quotient(V):
        y=R.choice(V); x=R.choice(V); a,g=atom(V,.6); q=fresh(); p=fresh(); o=R.choice(['>','>','>','>=','<']); z=R.choice([f'{y} <= {ty}(0)',f'{y} <= {ty}(0)',f'{y} == {ty}(0)']); w=R.choice([y,y,y,x]); V+=[q,p]
        def run(e):
            if (e[y]<=0 if '<' in z else e[y]==0): raise Ret
            e[q]=apply('/',g(e),e[y])
            if OPS[o](e[x],e[q]): raise Ret
            e[p]=apply('*',e[x],e[w])
        return f'if ({z}) {{ return {ty}(0); }} else {{ unit }}; let {q} = {a} / {y}; if ({x} {o} {q}) {{ return {ty}(0); }} else {{ unit }}; let {p} = {x} * {w}; ',run
    def choice(V):
        s,f=test(V); x,g=atom(V); y,h=atom(V); t=fresh()
        inner=list(V); body,run1=step(inner) if R.random()<.4 else ('',None); 
        if run1: x,g=inner[-1],(lambda e,v=inner[-1]:e[v])
        V.append(t)
        def run(e):
            if f(e):
                if run1: run1(e)
                e[t]=g(e)
            else: e[t]=h(e)
        return f'let {t} = if ({s}) {{ {body}{x} }} else {{ {y} }}; ',run
    def loop(V):
        i,s,t=fresh(),fresh(),fresh(); x,f=atom(V,.8); y,g=atom(V,.6); I=V+[i,s]; down=R.random()<.35
        b,h=atom(V,.4); o=R.choice(['>','>=','!=']) if down else R.choice(['<','<=','!=','<'])
        extra=cond(I) if R.random()<.3 else None; body=[]
        for _ in range(R.randint(0,2)): body.append(R.choice([step,step,guard,choice,quotient])(I))
        k=R.choice([1,1,1,2,3]); y2,g2=atom([v for v in I if v!=i],.1); so=R.choice(['+','-','*','keep','keep'])
        out=R.choice([i,s]); V.append(t); d='-' if down else '+'
        def run(e):
            a,c=f(e),g(e)
            for _ in range(300):
                z=dict(e); z[i],z[s]=a,c
                if not(OPS[o](a,h(z)) and (not extra or extra[1](z))): e[t]=z[out]; return
                for _,r in body: r(z)
                a2=apply(d,a,k); c=g2(z) if so=='keep' else apply(so,c,g2(z)); a=a2
            raise Ret
        nxt=y2 if so=='keep' else f'{{ {s} {so} {y2} }}'; pre=''
        if so!='keep': m=fresh(); pre=f'let {m} = {s} {so} {y2}; '; nxt=m
        return f'let {t} = loop ({i} = {x}, {s} = {y}) {{ if ({i} {o} {b}{" && "+extra[0] if extra else ""}) {{ {"".join(q for q,_ in body)}let {i}n = {i} {d} {ty}({k}); {pre}continue({i}n, {nxt}); }} else {{ break {out}; }} }}; ',run
    V=['a','b','c']; S=[]
    for _ in range(R.randint(1,3)): S.append(guard(V))
    for k in R.choices([step,guard,choice,quotient,loop],[2,2,1,2,3],k=R.randint(2,5)): S.append(k(V))
    src=f'fn f(a: {ty}, b: {ty}, c: {ty}) -> {ty} {{ {"".join(q for q,_ in S)}{V[-1]} }}\nfn main() -> unit {{ unit }}\n'
    P=sorted({lo,lo+1,hi,hi-1,0,1,2,3,5,9,16,60}|({-1,-2,-5} if lo else set()))
    def bad():
        for a,b,c in itertools.product(P,P,P):
            e={'a':a,'b':b,'c':c}
            try:
                for _,r in S: r(e)
            except Ret: pass
            except Bad: return a,b,c
    return src,bad
def one(x):
    seed,bins=x; src,bad=make(seed); r=[]
    for b in bins:
        try: q=subprocess.run([b,'--check','/dev/stdin'],input=src,capture_output=True,text=True,timeout=40); r.append('ok' if q.returncode==0 else (re.search(r'\[([\w-]+)\]',q.stderr) or [0,'?'+q.stderr[:80]])[1])
        except subprocess.TimeoutExpired: r.append('TIME')
    return seed,src,bad() if 'ok' in r else None,r
if __name__=='__main__':
    bins=[sys.argv[1]]+sys.argv[4:5]; s,n=int(sys.argv[2]),int(sys.argv[3]); C=collections.Counter(); W=[]; L=[]
    with ProcessPoolExecutor(4) as ex:
        for seed,src,b,r in ex.map(one,[(i,bins) for i in range(s,s+n)],chunksize=8):
            for i,k in enumerate(r):
                C[i,k]+=1
                if k=='ok' and b: W.append((i,seed,b))
            if len(r)>1 and r[1]=='ok' and r[0]!='ok': L.append((len(src),seed,r[0]))
    print(C.most_common(16)); print('FALSE ACCEPTANCES',len(W),W[:5],'lost',len(L),sorted(L)[:8])
    if '-v' in sys.argv: print(make(W[0][1])[0] if W else make(sorted(L)[0][1])[0] if L else '')
