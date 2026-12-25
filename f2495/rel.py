# 値どうしの関係（v = 8 - off など）を、束縛・field・Option・分岐・loop・書換えを通して運ぶ乱数。引数は分からない値なので、
# 小さい範囲の全部の引数をPythonで試して、引算の下抜けと範囲外を探す。使い方: SEC=秒 J=並列 python3 rel.py 開始 終了 compiler [旧compiler]
import random,sys,os,time,collections,itertools,re
from lib import *
class Bad(Exception): pass
class Out(Exception): pass
DOM=(0,1,3,5,7,8,9,12)
class G:
    def __init__(g,seed): g.r=random.Random(seed); g.k=0; g.pre=[]; g.V=['off','i','n']; g.B=['c','d']
    def nm(g,p='v'): g.k+=1; return f'{p}{g.k}'
    def pick(g): 
        return g.r.choice(g.V[-4:]) if g.r.random()<.6 else g.r.choice(g.V)
    def atom(g,cons=(0,1,2,8,8,8)):
        r=g.r
        if r.random()<.3: k=r.choice(cons); return f'usize({k})',lambda e,k=k:k
        x=g.pick(); return x,lambda e,x=x:e[x]
    def exp(g):
        r=g.r; t=r.random()
        if t<.55:
            a=(('usize(8)',lambda e:8) if r.random()<.7 else g.atom()); b=g.atom()
            if r.random()<.75:
                if r.random()<.85: g.guard(b,'<=',a)
                def f(e,a=a,b=b):
                    x,y=a[1](e),b[1](e)
                    if y>x: raise Bad('sub')
                    return x-y
                return f'{a[0]} - {b[0]}',f
            if r.random()<.9: g.guard(a,'<=',('usize(8)',lambda e:8)); g.guard(b,'<=',('usize(8)',lambda e:8))
            return f'{a[0]} + {b[0]}',lambda e,a=a,b=b:a[1](e)+b[1](e)
        return g.atom()
    def guard(g,a,o,b):
        if a[0].startswith('usize') and b[0].startswith('usize'): return
        def f(e):
            if not a[1](e)<=b[1](e): raise Out
        g.pre.append((f'if ({a[0]} <= {b[0]}) {{ unit }} else {{ return u8(0); }};',f))
    def st(g):
        s=g.st0(); p,g.pre=g.pre,[]
        def f(e):
            for _,h in p: h(e)
            s[1](e)
        return ' '.join([t for t,_ in p]+[s[0]]),f
    def cond(g):
        r=g.r
        if r.random()<.35: b=r.choice(g.B); return b,lambda e,b=b:e[b]
        a,b=g.atom(),g.atom(); o=r.choice(['<=','<','<','=='])
        return f'{a[0]} {o} {b[0]}',(lambda e,a=a,b=b,o=o:{'<=':a[1](e)<=b[1](e),'<':a[1](e)<b[1](e),'==':a[1](e)==b[1](e)}[o])
    def st0(g):
        r=g.r; t=r.random()
        if t<.2:
            a,b=g.pick(),g.atom(); o=r.choice(['<=','<='  ,'<'])
            def f(e):
                if not (e[a]<=b[1](e) if o=='<=' else e[a]<b[1](e)): raise Out
            return f'if ({a} {o} {b[0]}) {{ unit }} else {{ return u8(0); }};',f
        if t<.3: v=g.nm(); x=g.exp(); s=(f'let {v} = {x[0]};',lambda e:e.__setitem__(v,x[1](e)))
        elif t<.5:
            v=g.nm(); q,x,y=g.cond(),g.exp(),g.exp()
            s=(f'let {v} = if ({q[0]}) {{ {x[0]} }} else {{ {y[0]} }};',lambda e:e.__setitem__(v,x[1](e) if q[1](e) else y[1](e)))
        elif t<.62:
            v,p=g.nm(),g.nm('p'); x,y=g.exp(),g.exp(); fl=r.choice('ab')
            if r.random()<.5: s=(f'let x{p} = {x[0]}; let y{p} = {y[0]}; let {p} = S {{ a: x{p}, b: y{p} }}; let {v} = {p}@{fl};',lambda e:e.__setitem__(v,(x[1](e),y[1](e))['ab'.index(fl)]))
            else:
                q=g.cond(); z=g.exp(); s=(f'let x{p} = {x[0]}; let y{p} = {y[0]}; let z{p} = {z[0]}; let {p} = if ({q[0]}) {{ S {{ a: x{p}, b: y{p} }} }} else {{ S {{ a: z{p}, b: x{p} }} }}; let {v} = {p}@{fl};',
                    lambda e:(lambda X,Y,Z:e.__setitem__(v,((X,Y) if q[1](e) else (Z,X))['ab'.index(fl)]))(x[1](e),y[1](e),z[1](e)))
        elif t<.8:
            v,o=g.nm(),g.nm('o'); x,y=g.exp(),g.exp(); d=g.atom(); m=r.random()
            if m<.4: s=(f'let {o} = Option<usize>::Some({x[0]});',lambda e:x[1](e))
            elif m<.75: q=g.cond(); s=(f'let {o} = if ({q[0]}) {{ Option<usize>::Some({x[0]}) }} else {{ Option<usize>::None }};',lambda e:x[1](e) if q[1](e) else None)
            else: q=g.cond(); s=(f'let {o} = if ({q[0]}) {{ Option<usize>::Some({x[0]}) }} else {{ Option<usize>::Some({y[0]}) }};',lambda e:x[1](e) if q[1](e) else y[1](e))
            if r.random()<.25:
                # 直和の腕の取り違え
                q=g.cond(); s=(f'let {o} = if ({q[0]}) {{ W::L({x[0]}) }} else {{ W::R({y[0]}) }}; let {v} = match {o} {{ L(t{o}) => {{ t{o} }}, R(t{o}) => {{ {"t"+o if (same:=r.random()<.5) else d[0]} }}, }};',
                    lambda e,q=q:e.__setitem__(v,(lambda T,val:val if T or same else d[1](e))(*((1,x[1](e)) if q[1](e) else (0,y[1](e))))))
                g.V.append(v); return s
            early=r.random()<.5; h=s
            def f(e):
                w=h[1](e)
                if w is None:
                    if early: raise Out
                    w=d[1](e)
                e[v]=w
            s=(h[0]+f' let {v} = match {o} {{ None => {{ {"return u8(0);" if early else d[0]} }}, Some(t{o}) => {{ t{o} }}, }};',f)
        elif t<.9:
            v,j=g.nm(),g.nm('j'); x,y=g.exp(),g.exp(); k=r.choice([1,2]); q=g.cond(); mid=r.random()<.5; carry=r.random()<.5; ini=g.atom()
            w=g.nm('w'); 
            if carry and x[0].count(' - ')==0:
                # 運ぶ値を毎回置き換え、最後に取り出す
                def f(e):
                    W=ini[1](e)
                    for J in range(k): W=x[1](e)
                    e[v]=W
                s=(f'let {v} = loop ({j} = usize(0), {w} = {ini[0]}) {{ if ({j} < usize({k})) {{ continue({j} + usize(1), {x[0]}); }} else {{ break {w}; }} }};',f)
            elif mid: 
                def f(e): e[v]=x[1](e) if q[1](e) else y[1](e)
                s=(f'let {v} = loop ({j} = usize(0)) {{ if ({q[0]}) {{ break {x[0]}; }} else {{ unit }}; if ({j} < usize({k})) {{ continue({j} + usize(1)); }} else {{ break {y[0]}; }} }};',f)
            else: s=(f'let {v} = loop ({j} = usize(0)) {{ if ({j} < usize({k})) {{ continue({j} + usize(1)); }} else {{ break {x[0]}; }} }};',lambda e:e.__setitem__(v,x[1](e)))
        else:
            v,c=g.nm(),g.pick(); x=g.atom()
            q=r.random()<.5; b=r.choice(g.B)
            if c in('off','i','n'): m=g.nm('m'); pre=f'let {m} = {c}; '
            else: m=c; pre=''
            def f(e):
                if m!=c: e[m]=e[c]
                if not q or e[b]: e[m]=x[1](e)
                e[v]=e[m]
            w=f'loan_write({m}) {{ |w| store(w, {x[0]}) }}'
            s=(pre+(f'if ({b}) {{ {w}; unit }} else {{ unit }}; ' if q else w+'; ')+f'let {v} = {m};',f)
        g.V.append(v); return s
    def build(g):
        r=g.r; L=[g.st() for _ in range(r.randint(2,6))]
        a,b=g.pick(),g.pick()
        def chk(i,n=8):
            if i>=n: raise Bad('oob')
        if r.random()<.5:
            c=g.pick()
            def f(e):
                if e[a]<e[b]: chk(e[c]+e[a])
            U=(f'if ({a} < {b}) {{ read(element(s, {c} + {a})) }} else {{ u8(0) }}',f)
        elif r.random()<.5:
            i=g.pick()
            def f(e):
                if e[a]>8 or e[b]>8-e[a]: raise Bad('span')
            U=(f'let q = subspan(s, {a}, {b}); if ({i} < len(q)) {{ read(element(q, {i})) }} else {{ u8(0) }}',f)
        else: U=(f'read(element(s, {a}))',lambda e:chk(e[a]))
        L.append(U); body='\n '.join(t for t,_ in L)
        if os.environ.get('FORM')=='span': head='fn f(s: span<read,u8>, off: usize, i: usize, n: usize, c: bool, d: bool) -> u8 {\n let ls = len(s); if (usize(8) <= ls) { unit } else { return u8(0); };'
        else: head='fn f(r: ref<read,Array<u8,8>>, off: usize, i: usize, n: usize, c: bool, d: bool) -> u8 {\n let s = array_span(r);'
        src=f'struct S {{ a: usize, b: usize }}\nsum W {{ L(usize), R(usize) }}\n{head}\n {body}\n}}\nfn main() -> unit {{ unit }}\n'
        bad=None; hit=False
        for off,ii,n in itertools.product(DOM,DOM,DOM):
            for cc in(0,1):
                for dd in(0,1):
                    e=dict(off=off,i=ii,n=n,c=cc,d=dd)
                    try:
                        for _,h in L: h(e)
                        hit=True
                    except Out: pass
                    except Bad as x: return src,f'{x}{(off,ii,n,cc,dd)}',True
        return src,None,hit
def chk(c,p): r=run([c,'--check',p]); m=re.search(r'\[([\w-]+)\]',r.stderr); return r.returncode,m.group(1) if m else r.stderr[:60]
T0=time.time(); LIM=float(os.environ.get('SEC','40'))
def j(s):
    if time.time()-T0>LIM: return s,'skip','',''
    src,bad,hit=G(s).build(); p=f'/tmp/w/r/l{os.getpid()}.nl'; open(p,'w').write(src); n=chk(sys.argv[3],p); o=''
    if n[0]==0 and len(sys.argv)>4: o='both' if chk(sys.argv[4],p)[0]==0 else 'new'
    os.remove(p); return s,'bad' if bad else('good' if hit else 'nohit'),'OK' if not n[0] else('CRASH ' if n[0]!=3 else '')+n[1],o
if __name__=='__main__':
    with cf.ProcessPoolExecutor(int(os.environ.get('J','4'))) as ex: R=list(ex.map(j,range(int(sys.argv[1]),int(sys.argv[2])),chunksize=16))
    for k,v in collections.Counter(x[1:] for x in R).most_common(): print(v,*k)
    print('FALSEACCEPT',[x[0] for x in R if x[1]=='bad' and x[2]=='OK'][:10],'CRASH',[x[0] for x in R if x[2].startswith('CRASH')][:5])
