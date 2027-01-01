#!/usr/bin/env python3
"""同じ外側のDomainの持ち主 { ptr, Allocation } を、if、match、確保のmatch、break、continue で選ぶ乱数。通った物を全部 ASan で動かす。
Domain の取違えは動かしても見えないので、作る側で本当の Domain を覚え、印（bad）を付ける。FN=1 なら、関数の仮引数で受けて中で選ぶ。FN=2 なら、ptr と Allocation を別々の仮引数で受け、中で包みに組む（呼ぶ側と中の両方で組を取り違える物を混ぜる）。
usage: [FN=1] shared34.py 種 本数 NEWLANGC  （show:種 で1本を表示）"""
import sys,os,random,re,collections; sys.path.insert(0,__file__.rsplit('/',1)[0]); A=sys.argv[1:]; sys.argv=['x']; import run
from concurrent.futures import ThreadPoolExecutor
HEAD='''struct Letter { seal: u8 }
struct Box { root: ptr<Letter>, room: Allocation }
fn pass(b: Box) -> Box { b }
'''
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.risk=s.r.choice([0,0,.08,.2]); s.D={}; s.T={}; s.bad=False
    def nm(s,p): s.n+=1; return f'{p}x{s.n}'
    def val(s): return s.r.choice(['u8(1)','u8(1)','u8(2)','u8(3)']+(['u8(200)'] if s.r.random()<s.risk*2 else []))
    def idx(s,v): t=s.nm('t'); return f'let {t} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(0) }}; let {s.nm("g")} = loan_read({t}) {{ |q| read(element(array_span(q), usize({v}))) }}; '
    def split(s,o): p,m=s.nm('p'),s.nm('m'); return f'let Box {{ root: {p}, room: {m} }} = {o}; ',[p,m,s.D[o],s.T[o]]
    def use(s,n): s.bad|=n[2]!=n[3]
    def same(s,*o): s.bad|=len({s.T[x] for x in o})>1
    def whole(s,n): x=s.nm('o'); s.D[x]=n[2]; s.T[x]=n[3]; return f'let {x} = Box {{ root: {n[0]}, room: {n[1]} }}; ',x
    def shut(s,o,val=None):
        t,n=s.split(o); s.use(n); v=val or s.nm('h'); e=s.nm('e')
        return t+f'let {v} = loan_read({n[2]}) {{ |s| let w = ref_from_ptr(read, {n[0]}, s); read(w@seal) }}; let {e} = loan_exclusive_read({n[2]}) {{ |w| destroy({n[0]}, w) }}; deallocate({n[1]}, erase_slot<Letter>({e})); ',v
    def dom(s): return 'u2' if s.two and s.r.random()<max(s.risk,.08 if s.r.random()<.3 else 0) else 'u1'
    def make(s,no,f):
        """置き場を1つ確保し、f(名前) を続ける。no は確保できない時の式。"""
        g,m,w,i,q=(s.nm(x) for x in'gmwiq'); u=s.dom(); t,x=s.whole([q,m,u,u])
        return f'match try_allocate_one<Letter>() {{ None => {{ {no} }}, Some({g}) => {{ let OneBacking {{ allocation: {m}, raw: {w} }} = {g}; let {i} = into_slot<Letter>({w}); let {q} = loan_read({u}) {{ |s| initialize({i}, Letter {{ seal: {s.val()} }}, s) }}; {t}{f(x)} }}, }}'
    def ops(s,E,P,deep):
        r=s.r; t=''
        for _ in range(r.choice([0,1,1,2,2,3])):
            i=r.randrange(len(E)); k=r.choice(['read','read','write','remake','fresh','fresh','swap','keep','both','func','sum','sum'])
            if k in('read','write','remake','keep'):
                a,n=s.split(E[i]); t+=a; p=n[0]
                if k=='keep': P.append(n[0])
                elif k=='remake':
                    e,q=s.nm('e'),s.nm('q'); u=s.dom() if r.random()<s.risk*2 else n[2]
                    t+=f'let {e} = loan_exclusive_read({n[2]}) {{ |w| destroy({n[0]}, w) }}; let {q} = loan_read({u}) {{ |s| initialize({e}, Letter {{ seal: {s.val()} }}, s) }}; '; s.use(n); n=[q,n[1],u,u]
                else:
                    s.use(n)
                    if P and r.random()<s.risk*3: p=r.choice(P)
                    elif P and r.random()<.3: p=P[-1]
                    if k=='write': t+=f'loan_read({n[2]}) {{ |s| let w = ref_from_ptr(write, {p}, s); store(w@seal, {s.val()}) }}; '
                    else:
                        v=s.nm('v'); t+=f'let {v} = loan_read({n[2]}) {{ |s| let w = ref_from_ptr(read, {p}, s); read(w@seal) }}; '
                        if r.random()<.6: t+=s.idx(v) if r.random()<.5 else f'let {s.nm("g")} = if ({v} < u8(4)) {{ {s.idx(v)}u8(1) }} else {{ u8(1) }}; '
                a,E[i]=s.whole(n); t+=a
            elif k=='fresh':
                old=E[i]; x=s.nm('o'); s.D[x]=s.D[old]; s.T[x]=s.T[old]; f0=[]; bad=r.random()<s.risk*.4
                t+=f'let {x} = '+s.make(old,lambda z:(f0.append(z) or '')+('' if bad else s.shut(old)[0])+z)+'; '; s.same(old,f0[0]); E[i]=x
            elif k=='swap' and len(E)>1: j=r.randrange(len(E)); E[i],E[j]=E[j],E[i]
            elif k=='both' and len(E)>1:
                j=(i+1)%len(E); a,n=s.split(E[i]); b,m=s.split(E[j]); t+=a+b
                if r.random()<s.risk*2: h=r.randrange(2); n[h],m[h]=m[h],n[h]
                elif r.random()<.5: n,m=m,n
                a,E[i]=s.whole(n); b,E[j]=s.whole(m); t+=a+b
            elif k=='func' and r.random()<.4: x=s.nm('o'); s.D[x]=s.D[E[i]]; s.T[x]=s.T[E[i]]; t+=f'let {x} = pass({E[i]}); '; E[i]=x
            elif k=='sum' and deep:
                # 片方の腕だけ変える。2人から1人を選ぶ形も
                x=s.nm('o'); y=[E[i]]; Q=list(P); cnd=r.choice(['c','d'])
                if len(E)>1 and r.random()<.5:
                    j=r.choice([h for h in range(len(E)) if h!=i]); z=[E[j]]; a=s.ops(y,Q,deep-1); b=s.ops(z,list(P),deep-1); q1,q2=E[i],E[j]
                    t+=f'let {x} = if ({cnd}) {{ {a}{s.shut(q2)[0]}{y[0]} }} else {{ {b}{s.shut(q1)[0]}{z[0]} }}; '; s.D[x]=s.D[y[0]]; s.T[x]=s.T[y[0]]; s.same(y[0],z[0])
                    del E[j]; E[E.index(q1)]=x; return t
                a=s.ops(y,Q,deep-1); t+=f'let {x} = if ({cnd}) {{ {a}{y[0]} }} else {{ {E[i]} }}; '; s.D[x]=s.D[E[i]]; s.T[x]=s.T[E[i]]; s.same(y[0],E[i]); E[i]=x
        return t
    def end(s,E,risk=True):
        t=''
        for o in E:
            if risk and s.r.random()<s.risk*.3: continue
            a,v=s.shut(o); t+=a
            if s.r.random()<.3: t+=s.idx(v)
        return t
    def loop(s,E,P):
        r=s.r; m=len(E); ls=[s.nm('l') for _ in E]; res=r.randrange(m); t=''
        for l,o in zip(ls,E): s.D[l]=s.D[o]; s.T[l]=s.T[o]
        L=[f'{l} = {o}' for l,o in zip(ls,E)]; pv=s.nm('y'); outp=P and r.random()<.4
        if outp: L.append(f'{pv} = {P[-1]}')
        cnt=s.nm('i'); L.append(f'{cnt} = u8(0)'); N=r.choice([1,2,3]); F=list(ls); Q=([pv] if outp else [])+(P if r.random()<s.risk*3 else [])
        def leave(F): return s.end([x for j,x in enumerate(F) if j!=res])+f'break {F[res]};'
        def nxt(F):
            for l,o in zip(ls,F): s.same(l,o)
            pt=''; v=list(F)
            if outp:
                a,n=s.split(F[0]); pt+=a; c,o=s.whole(n); pt+=c; v[0]=o; v.append(n[0] if r.random()>s.risk*2 else pv)
            return pt+f'continue({", ".join(v)}, {cnt} + u8(1));'
        def step(F,Q,deep):
            while True:
                K=list(F); keep=s.bad; a=s.ops(K,Q,deep)
                if len(K)==m: F[:]=K; return a
                s.bad=keep
        body=step(F,list(Q),1) if r.random()<.35 else ''
        body+=f'if ({cnt} >= u8({N})) {{ {leave(list(F))} }} else {{ unit }}; '
        if r.random()<.5: K=list(F); a=step(K,list(Q),0); body+=f'if ({r.choice(["c","d"])}) {{ {a}{nxt(K) if r.random()<.75 else leave(K)} }} else {{ unit }}; '
        body+=step(F,Q,1)+nxt(F); o=s.nm('o'); s.D[o]=s.D[ls[res]]; s.T[o]=s.T[ls[res]]
        return f'let {o} = loop ({", ".join(L)}) {{ {body} }}; ',o
    def go(s):
        r=s.r; m=r.choice([1,2,2,3]); s.two=r.random()<.35; s.fin=r.random()
        P=[]; fin='finalize_domain(u1); '+('finalize_domain(u2); ' if s.two else '')
        def inner(E):
            E=list(E); t=s.ops(E,P,1) if r.random()<.7 else ''
            if r.random()<.75: a,o=s.loop(E,P); t+=a; E=[o]
            t+=s.ops(E,P if r.random()<s.risk*3 else [],1)
            if r.random()<s.risk*.5: t+=fin+s.end(E)+'u8(1)'
            else: t+=s.end(E)+fin+'u8(1)'
            return t
        def nest(E,left):
            if not left and FN:
                # 仮引数で受ける。呼ぶ側の本当の Domain は s.T。関数の中では、全部 u1 と思うか、本当の通りと思うか
                X=[s.nm('a') for _ in E]; flip=s.two and r.random()<.15; sw={'u1':'u2','u2':'u1'}
                for x,o in zip(X,E): s.T[x]=sw[s.T[o]] if flip else s.T[o]; s.D[x]='u1' if r.random()<.3 else s.T[x]
                us=['u1']+['u2']*s.two; s.fn=f'fn f({", ".join(f"{x}: Box" for x in X)}, c: bool, d: bool, {", ".join(u+": LifetimeDomain" for u in us)}) -> u8 {{ {inner(X)} }}\n'
                if FN==2:
                    k=len(X); ps=[s.nm('p') for _ in X]; ms=[s.nm('m') for _ in X]; id0=list(range(k)); mix=lambda q:s.r.sample(id0,k) if s.r.random()<q else id0
                    # 中で包み i は ptr a[i] と Allocation b[i]。呼ぶ側は仮引数 j に、本物の c1[j] の ptr と c2[j] の Allocation を渡す
                    a1,b1,c1,c2=mix(.15),mix(.15),mix(.2),mix(.2); s.bad|=any(c1[a1[i]]!=c2[b1[i]] for i in id0)
                    for i in id0: s.bad|=s.T[E[c1[a1[i]]]]!=s.T[E[i]]
                    head=''.join(f'let {x} = Box {{ root: {ps[a1[i]]}, room: {ms[b1[i]]} }}; ' for i,x in enumerate(X)); body=s.fn.split(' -> u8 { ',1)[1]
                    order=[(f'{ps[i]}: ptr<Letter>',0,i) for i in id0]+[(f'{ms[i]}: Allocation',1,i) for i in id0]; s.r.shuffle(order)
                    s.fn=f'fn f({", ".join(o[0] for o in order)}, c: bool, d: bool, {", ".join(u+": LifetimeDomain" for u in us)}) -> u8 {{ {head}{body}'
                    o1=[(s.nm('p'),s.nm('m')) for _ in E]; op=''.join(f'let Box {{ root: {p}, room: {m} }} = {e}; ' for (p,m),e in zip(o1,E))
                    return op+f'f({", ".join(o1[(c1,c2)[w][j]][w] for _,w,j in order)}, c, d, {", ".join(us[::-1] if flip else us)})'
                return f'f({", ".join(E)}, c, d, {", ".join(us[::-1] if flip else us)})'
            return inner(E) if not left else s.make(s.end(E,False)+fin+'u8(0)',lambda x:nest(E+[x],left-1))
        s.fn=''; t=nest([],m)
        return HEAD+s.fn+f'export(c) fn go(c: bool, d: bool) -> u8 {{ let u1 = lifetime_domain(); {"let u2 = lifetime_domain(); " if s.two else ""}{t} }}\nfn main() -> unit {{ unit }}\n'
FN=int(os.environ.get('FN','0'))
def prog(seed):
    g=G(seed); t=g.go(); BAD[seed]=g.bad; return t
BAD={}
if __name__=='__main__':
    if A[0].startswith('show:'): print(prog(int(A[0][5:]))); sys.exit()
    s0,N=int(A[0]),int(A[1]); S=[s0*10**6+i for i in range(N)]; R={}
    for k in A[2:]:
        c=collections.Counter(); ex=collections.defaultdict(list)
        with ThreadPoolExecutor(4) as p:
            for s,(q,l,g,r) in zip(S,p.map(lambda s:run.run(k,prog(s)),S)):
                c['受理' if q==0 else '断る '+g]+=1
                if (q==0)!=(l==0): ex['食い違い'].append(s)
                if r and r!='動いた': ex['!!! '+re.sub(r'0x\w+|\d+','',r)[:80]].append(s)
                if q not in(0,3) or 'INTERNAL' in g: ex[f'異常 {q} {g}'].append(s)
                c['印が悪い']+=BAD[s]
                if q==0 and BAD[s]: ex['印が悪い物を受理'].append(s)
                if R.get(s)==0 and q: ex['前の版は受理 '+g].append(s)
                R[s]=q
        print(k,N,c.most_common(18)); [print('  ',a,len(v),v[:6]) for a,v in ex.items()]
