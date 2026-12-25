# One relation (x = 8 - off) is carried through copies, writes, sums, joins, loops and calls. Python decides.
# SEC= J= python3 carry.py start end newlangc [old newlangc]
import re,sys,os,random,time,subprocess,itertools,collections
from concurrent.futures import ThreadPoolExecutor
class Out(Exception): pass
SPAN,BOX=os.environ.get('FORM')=='span',os.environ.get('BOX')
FN='''struct R { m: usize, l: usize, o: usize }
sum W { L(usize), N(usize) }
fn pick(c: bool, x: usize, y: usize) -> usize { if (c) { x } else { y } }
fn early(c: bool, x: usize, y: usize) -> usize { if (c) { return x; } else { unit }; y }
fn room(off: usize, y: usize) -> usize { if (off <= usize(8)) { usize(8) - off } else { y } }
fn roome(off: usize, y: usize) -> usize { if (off <= usize(8)) { return usize(8) - off; } else { unit }; y }
fn roomy(off: usize, y: usize) -> usize { let k = room(off, y); let j = room(y, off); if (k <= j) { k } else { y } }
fn small(x: usize, y: usize) -> usize { if (x <= y) { x } else { y } }
fn twice(c: bool, x: usize, y: usize) -> usize { let k = pick(c, x, y); pick(c, y, k) }
fn way(c: bool, x: usize, y: usize) -> W { if (c) { W::L(x) } else { W::N(y) } }
fn wrap(x: usize, y: usize) -> R { R { m: x, l: y, o: x } }
fn put(z: ref<write,R>, x: usize, y: usize) -> unit { store(z, R { m: x, l: y, o: x }) }
fn putif(z: ref<write,R>, c: bool, x: usize) -> unit { if (c) { store(z, R { m: x, l: x, o: x }) } else { unit } }
'''
room=lambda o,y:8-o if o<=8 else y
def small(x,y): return x if x<=y else y
def roomy(o,y):
    k,j=room(o,y),room(y,o); return k if k<=j else y
class G:
    def __init__(g,r): g.r=r; g.k=0; g.U=['w','x0']; g.P=[]; g.S=[]; g.last='x0'
    def nm(g,p): g.k+=1; return p+str(g.k)
    def u(g):
        t=g.r.random()
        return g.last if t<.45 else 'x0' if t<.6 else g.r.choice(g.U)
    def b(g): return g.r.choice('cd')
    def cond(g):
        if g.r.random()<.6: v=g.b(); return v,lambda e:e[v]
        x,y=g.u(),g.r.choice(g.U+['i']); return f'{x} <= {y}',lambda e:e[x]<=e[y]
    def leaf(g):   # a value on one edge
        if BOX and g.r.random()<.6:
            x=g.u(); k=g.r.randint(0,9); t=g.r.randrange(5)
            if t==0: return f'usize({k})',lambda e:k
            if t==1: return f'{x} % usize({k+1})',lambda e:e[x]%(k+1)
            if t==2: return f'{x} / usize({k+1})',lambda e:e[x]//(k+1)
            if t==3: return f'pick({"cd"[k%2]}, usize({k}), {x})',lambda e:k if e['cd'[k%2]] else e[x]
            return f'room(usize({k}), {x})',lambda e:room(k,e[x])
        t=g.r.random(); x,y=g.u(),g.u()
        if t<.5: return x,lambda e:e[x]
        if t<.62: return 'usize(0)',lambda e:0
        if t<.74: return ('n' if SPAN else 'usize(8)')+' - off',lambda e:e['n']-e['off']
        if t<.86: return f'if ({x} <= {y}) {{ {x} }} else {{ {y} }}',lambda e:small(e[x],e[y])
        return f'if ({x} <= {y}) {{ {y} - {x} }} else {{ {x} }}',lambda e:e[y]-e[x] if e[x]<=e[y] else e[x]
    def setu(g,v): g.U.append(v); g.last=v
    def st(g):
        r=g.r; t=r.random()
        if t<.16 or (t<.52 and not g.P):
            p=g.nm('p'); f=[g.u() for _ in 'mlo']; g.P.append(p)
            if r.random()<.25: return f'let {p} = wrap({f[0]}, {f[1]});',lambda e:e.__setitem__(p,[e[f[0]],e[f[1]],e[f[0]]])
            if r.random()<.2 and len(g.P)>1: q=g.P[-2]; a=g.b(); return f'let {p} = if ({a}) {{ {q} }} else {{ R {{ m: {f[0]}, l: {f[1]}, o: {f[2]} }} }};',lambda e:e.__setitem__(p,list(e[q]) if e[a] else [e[x] for x in f])
            return f'let {p} = R {{ m: {f[0]}, l: {f[1]}, o: {f[2]} }};',lambda e:e.__setitem__(p,[e[x] for x in f])
        if t<.23: q=r.choice(g.P); p=g.nm('p'); g.P.append(p); return f'let {p} = {q};',lambda e:e.__setitem__(p,list(e[q]))
        if t<.35:
            p=r.choice(g.P); k=r.randrange(3); x=g.u(); w=f'loan_write({p}@{"mlo"[k]}) {{ |z| store(z, {x}) }}'; m=r.random(); a=g.b(); j=g.nm('j')
            if m<.5: return w+';',lambda e:e[p].__setitem__(k,e[x])
            if m<.75: return f'if ({a}) {{ {w}; unit }} else {{ unit }};',lambda e:e[p].__setitem__(k,e[x]) if e[a] else None
            return f'loop ({j} = usize(0)) {{ if ({j} < i) {{ {w}; continue({j} + usize(1)); }} else {{ break unit; }} }};',lambda e:e[p].__setitem__(k,e[x]) if e['i'] else None
        if t<.39:
            p=r.choice(g.P); x,y=g.u(),g.u(); a=g.b()
            if r.random()<.5: return f'loan_write({p}) {{ |z| put(z, {x}, {y}) }};',lambda e:e.__setitem__(p,[e[x],e[y],e[x]])
            return f'loan_write({p}) {{ |z| putif(z, {a}, {x}) }};',lambda e:e.__setitem__(p,[e[x]]*3) if e[a] else None
        if t<.52:
            p=r.choice(g.P); n=[g.nm(k) for k in 'mlo']
            def f(e): e.update(zip(n,e[p]))
            g.U+=n; g.last=r.choice(n); return f'let R {{ m: {n[0]}, l: {n[1]}, o: {n[2]} }} = {p};',f
        if t<.62 or (t<.74 and not g.S):
            s=g.nm('s'); x,y=g.u(),g.u(); q=g.cond(); m=r.random()
            if m<.3: T,F=f'W::L({x})',lambda e:('L',e[x])
            elif m<.65: k=r.choice('LN'); T,F=f'if ({q[0]}) {{ W::L({x}) }} else {{ W::{k}({y}) }}',lambda e:('L',e[x]) if q[1](e) else (k,e[y])
            elif m<.8 and g.S: o=r.choice(g.S); T,F=f'if ({q[0]}) {{ W::L({x}) }} else {{ {o} }}',lambda e:('L',e[x]) if q[1](e) else e[o]
            elif m<.88 and g.S: o=r.choice(g.S); T,F=o,lambda e:e[o]
            else: a=g.b(); T,F=f'way({a}, {x}, {y})',lambda e:('L',e[x]) if e[a] else ('N',e[y])
            g.S.append(s); return f'let {s} = {T};',lambda e:e.__setitem__(s,F(e))
        if t<.74:
            s=r.choice(g.S); v=g.nm('v'); a=[g.leaf() for _ in 'LN']; pl=[r.random()<.65 for _ in 'LN']; sm=r.random()<.3
            tx=[f'k{v}' if pl[i] else a[i][0] for i in (0,1)]
            def f(e): K,z=e[s]; i='LN'.index(K); e[v]=z if pl[i] else a[i][1](e)
            g.setu(v); return f'let {v} = match {s} {{ L(k{v}) => {{ {tx[0]} }}, N(k{v}) => {{ {tx[1]} }}, }};',f
        if t<.83:
            v=g.nm('v'); q=g.cond(); a,b=g.leaf(),g.leaf(); g.setu(v); return f'let {v} = if ({q[0]}) {{ {a[0]} }} else {{ {b[0]} }};',lambda e:e.__setitem__(v,a[1](e) if q[1](e) else b[1](e))
        if t<.91:
            v,j,h=g.nm('v'),g.nm('j'),g.nm('h'); q=g.cond(); a,b=g.leaf(),g.leaf(); x,y=g.u(),g.u(); g.last=None; m=r.random()
            g.setu(v)
            if m<.6: return f'let {v} = loop ({j} = usize(0)) {{ if ({j} < i) {{ if ({q[0]}) {{ let y{v} = {a[0]}; break y{v}; }} else {{ unit }}; continue({j} + usize(1)); }} else {{ let y{v} = {b[0]}; break y{v}; }} }};',lambda e:e.__setitem__(v,a[1](e) if e['i'] and q[1](e) else b[1](e))
            return f'let {v} = loop ({j} = usize(0), {h} = {x}) {{ if ({j} < i) {{ continue({j} + usize(1), {y}); }} else {{ break {h}; }} }};',lambda e:e.__setitem__(v,e[y] if e['i'] else e[x])
        if t<.97:
            v=g.nm('v'); x,y=g.u(),g.u(); a=g.b(); g.setu(v)
            T,F=r.choice([(f'pick({a}, {x}, {y})',lambda e:e[x] if e[a] else e[y]),(f'early({a}, {x}, {y})',lambda e:e[x] if e[a] else e[y]),(f'room(off, {y})',lambda e:room(e['off'],e[y])),(f'room({x}, {y})',lambda e:room(e[x],e[y])),(f'roome(off, {y})',lambda e:room(e['off'],e[y])),(f'roomy(off, {y})',lambda e:roomy(e['off'],e[y])),(f'small({x}, {y})',lambda e:small(e[x],e[y])),(f'twice({a}, {x}, {y})',lambda e:e[y] if e[a] else e[y])])
            return f'let {v} = {T};',lambda e:e.__setitem__(v,F(e))
        x,y=g.u(),g.r.choice(g.U)
        def f(e):
            if not e[x]<=e[y]: raise Out
        return f'if ({x} <= {y}) {{ unit }} else {{ return u8(0); }};',f
def gen(seed):
    r=random.Random(seed); g=G(r); L=[g.st() for _ in range(r.randint(1,5))]
    if g.last is None or g.last=='x0':
        L.append(g.st())
    v=g.last or r.choice(g.U); m=r.random()
    if m<.6: U,ok=f'if (i < {v}) {{ read(element(s, off + i)) }} else {{ u8(0) }}',lambda e:not e['i']<e[v] or e['off']+e['i']<e['n']
    elif m<.8: U,ok=f'let q = subspan(s, off, {v}); u8(0)',lambda e:e['off']+e[v]<=e['n']
    else: U,ok=f'let z = {"n" if SPAN else "usize(8)"} - {v}; u8(0)',lambda e:e[v]<=e['n']
    N='n' if SPAN else 'usize(8)'
    head='fn f(s: span<read,u8>, off: usize, i: usize, w: usize, c: bool, d: bool) -> u8 {\n let n = len(s);' if SPAN else 'fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, w: usize, c: bool, d: bool) -> u8 {\n let s = array_span(a);'
    src=FN+head+f' if (off <= {N}) {{ unit }} else {{ return u8(0); }}; if (w <= usize(9)) {{ unit }} else {{ return u8(0); }};\n let x0 = {N} - off;\n '+'\n '.join(t for t,_ in L)+f'\n {U}\n}}\nfn main() -> unit {{ unit }}\n'
    if os.environ.get('DIRECT'): src=re.sub(r'let R \{ m: (\w+), l: (\w+), o: (\w+) \} = (\w+);',r'let \1 = \4@m; let \2 = \4@l; let \3 = \4@o;',src)   # 分解の代わりに w@field
    hit=False; bad=None
    for n,off,i,w in itertools.product((0,1,5,8,9) if SPAN else (8,),(0,1,3,7,8),(0,1,2,7),(0,1,5,8,9)):
        if off>n: continue
        for c in (0,1):
            for d in (0,1):
                e=dict(off=off,i=i,w=w,c=c,d=d,n=n,x0=n-off)
                try:
                    for _,f in L: f(e)
                except Out: continue
                hit=True
                if not ok(e): bad=(n,off,i,w,c,d); break
            if bad: break
        if bad: break
    return src,'bad' if bad else 'good' if hit else 'nohit',bad
def chk(k,s):
    q=subprocess.run([k,'--check','/dev/stdin'],input=s.encode(),capture_output=True,timeout=20); t=(q.stdout+q.stderr).decode(errors='replace')
    return 'OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'Sanitizer' in t else t[t.find('[')+1:t.find(']')]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); ks=sys.argv[3:]; t0=time.time(); lim=float(os.environ.get('SEC','50'))
    if b==a+1: x=gen(a); print(x[0],x[1:],[chk(k,x[0]) for k in ks]); sys.exit()
    def one(s):
        if time.time()-t0>lim: return None
        x=gen(s); return s,x[1],[chk(k,x[0]) for k in ks],len(x[0])
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex: R=[x for x in ex.map(one,range(a,b)) if x]
    print('ran',len(R))
    for i,k in enumerate(ks):
        print('==',k)
        for (x,y),m in collections.Counter((x,v[i]) for _,x,v,_ in R).most_common(): print('  ',m,x,y,[s for s,p,v,_ in R if (p,v[i])==(x,y)][:2])
        fa=sorted((l,s) for s,x,v,l in R if x=='bad' and v[i]=='OK'); print('  FALSEACCEPT',len(fa),[s for _,s in fa[:10]])
