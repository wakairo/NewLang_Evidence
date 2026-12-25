# Facts that hold only on one arm: comparisons, %, /, >>, ranges. Every small actual is tried.
# SEC=sec J=jobs python3 arm.py start end newlangc [other newlangc]
import sys,os,random,time,itertools,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
class Ret(Exception): pass
class Val(Exception): pass
OPS={'<':lambda x,y:x<y,'<=':lambda x,y:x<=y,'>':lambda x,y:x>y,'>=':lambda x,y:x>=y,'!=':lambda x,y:x!=y,'==':lambda x,y:x==y}
def callv(f,e):
    try: return f(e)
    except Val as v: return v.args[0]
class G:
    def __init__(g,r): g.r=r; g.n=0; g.fns=[]; g.mode='fn'
    def bind(g,v,t): return f'let {v} = {t};' if isinstance(t,str) else f'{t[1]} let {v} = {t[2]};'
    def new(g): g.n+=1; return f'v{g.n}'
    def atom(g,vs,lit=.2):
        if g.r.random()<lit:
            k=g.r.choice([0,1,2,3,5,7]); return f'usize({k})',lambda e:k
        v=g.r.choice(vs); return v,lambda e:e[v]
    def cmp(g,vs):
        a,b=g.atom(vs,0),g.atom(vs,.45); o=g.r.choice(['<','<=','<=','!=','>','>=','=='])
        return f'{a[0]} {o} {b[0]}',lambda e:OPS[o](a[1](e),b[1](e))
    def cond(g,vs):
        t=g.r.random()
        if t<.3: v=g.r.choice(['c','d']); return v,lambda e:e[v]
        return g.cmp(vs)
    def leave(g,vs):   # text, action
        if g.mode=='callee':
            a=g.atom(vs)
            def f(e): raise Val(a[1](e))
            return f'return {a[0]};',f
        def f(e): raise Ret
        return g.r.choice({'fn':['return u8(0);'],'inner':['return u8(0);'],'body':['return u8(0);','break u8(0);','continue(i + usize(1));']}[g.mode]),f
    def guard(g,vs):   # early exit on the other side
        c=g.cmp(vs); l=g.leave(vs)
        def f(e):
            if not c[1](e): l[1](e)
        return (f'if ({c[0]}) {{ unit }} else {{ {l[0]} }};' if g.r.random()<.6 else f'if (!({c[0]})) {{ {l[0]} }} else {{ unit }};' if 0 else f'if ({c[0]}) {{ unit }} else {{ {l[0]} }};'),f
    def arith(g,vs):   # with the check that admits it, as an if with a value
        x=g.r.choice(vs); t=g.r.random()
        if t<.45:
            y=g.r.choice(vs); o=g.r.choice(['%','%','/'])
            return ('('+x,o,y),f'{y} != usize(0)',lambda e:e[y]!=0,f'{x} {o} {y}',lambda e:(e[x]%e[y] if o=='%' else e[x]//e[y])
        if t<.8:
            k=g.r.choice([2,3,4]); lim=g.r.choice([3,5,7]); o=g.r.choice(['/','%'])
            return None,f'{x} <= usize({lim})',lambda e:e[x]<=lim,f'{x} {o} usize({k})',lambda e:(e[x]//k if o=='/' else e[x]%k)
        y=g.r.choice(vs)
        return None,f'{y} <= {x}',lambda e:e[y]<=e[x],f'{x} - {y}',lambda e:e[x]-e[y]
    def block(g,vs,d,inner):   # inner: may leave the function early
        vs=list(vs); T=[]; F=[]
        for _ in range(g.r.choice([0,0,1,1,2])):
            if inner and g.r.random()<.45: s=g.guard(vs); T.append(s[0]); F.append(s[1])
            else:
                v=g.new(); s=g.val(vs,d-1,inner); T.append(g.bind(v,s[0])); F.append(lambda e,v=v,s=s:e.__setitem__(v,s[1](e))); vs.append(v)
        a=g.atom(vs[-1:] if len(vs)>3 and g.r.random()<.6 else vs)
        def f(e):
            e=dict(e)
            for h in F: h(e)
            return a[1](e)
        return '{ '+' '.join(T)+(' ' if T else '')+a[0]+' }',f
    def val(g,vs,d,inner):
        t=g.r.random()
        if d<=0 or t<.4:
            _,ct,cf,vt,vf=g.arith(vs); z=g.atom(vs)
            if inner and g.r.random()<.3:
                l=g.leave(vs)
                def f(e):
                    if not cf(e): l[1](e)
                    return vf(e)
                return f'if ({ct}) {{ {vt} }} else {{ {l[0]} }}',f
            if g.r.random()<.25: return f'if ({ct}) {{ {z[0]} }} else {{ usize(0) }}',lambda e:z[1](e) if cf(e) else 0
            return f'if ({ct}) {{ {vt} }} else {{ {z[0]} }}',lambda e:vf(e) if cf(e) else z[1](e)
        if t<.55:   # through a call
            ps=['a','b','p']; n=len(g.fns); g.fns.append(None); m0=g.mode; g.mode='callee'; s=g.block(ps,d-1,r_:=g.r.random()<.5); g.mode=m0; as_=[g.r.choice(vs) for _ in ps]
            g.fns[n]=f'fn g{n}(a: usize, b: usize, p: usize, c: bool, d: bool) -> usize {s[0]}'
            return f'g{n}({", ".join(as_)}, c, d)',lambda e:callv(s[1],{**dict(zip(ps,[e[x] for x in as_])),'c':e['c'],'d':e['d']})
        if t<.67:   # MATCH: the payload is computed on one arm
            c=g.cond(vs); m=g.new(); x,y=g.block(vs,d-1,inner),g.block(vs,d-1,inner)
            p1,p2=g.block(vs+['k'+m],d-1,inner),g.block(vs+['k'+m],d-1,inner)
            def f(e): return p1[1]({**e,'k'+m:x[1](e)}) if c[1](e) else p2[1]({**e,'k'+m:y[1](e)})
            wrap=lambda b,V:b[0][:-2].rsplit(' ',1)[0]+f' W::{V}({b[0][:-2].rsplit(" ",1)[1]}) }}'
            return f'match if ({c[0]}) {wrap(x,"L")} else {wrap(y,"R")} {{ L(k{m}) => {p1[0]}, R(k{m}) => {p2[0]}, }}' if 0 else ('#',f'let w{m} = if ({c[0]}) {wrap(x,"L")} else {wrap(y,"R")};',f'match w{m} {{ L(k{m}) => {p1[0]}, R(k{m}) => {p2[0]}, }}'),f
        if t<.78:   # LOOP: one break on each path
            c=g.cond(vs); m0=g.mode; g.mode='inner' if m0=='body' else m0; x,y=g.block(vs,d-1,inner),g.block(vs,d-1,inner); g.mode=m0; i=g.new()
            br=lambda b:b[0][:-2].rsplit(' ',1)[0]+' break '+b[0][:-2].rsplit(' ',1)[1]+'; }'
            return f'loop ({i} = usize(0)) {{ if ({c[0]}) {br(x)} else {br(y)} }}',lambda e:x[1](e) if c[1](e) else y[1](e)
        c=g.cond(vs); x,y=g.block(vs,d-1,inner),g.block(vs,d-1,inner)
        return f'if ({c[0]}) {x[0]} else {y[0]}',lambda e:x[1](e) if c[1](e) else y[1](e)
def gen(seed):
    r=random.Random(seed); g=G(r); vs=['a','b','p']; T=[]; F=[]
    wrap=r.random()<.35; g.mode='body' if wrap else 'fn'
    for _ in range(r.choice([1,1,2])):
        v=g.new(); s=g.val(vs,2,True); T.append(g.bind(v,s[0])); F.append(lambda e,v=v,s=s:e.__setitem__(v,s[1](e))); vs.append(v)
    lets=vs[3:]
    for _ in range(r.choice([1,1,2])):   # name the joined value on the path
        v=r.choice(lets); w=r.choice([x for x in vs if x!=v]); o=r.choice(['<=','<','>=']); T.append(f'if ({v} {o} {w}) {{ unit }} else {{ return u8(0); }};')
        def h(e,v=v,w=w,o=o):
            if not OPS[o](e[v],e[w]): raise Ret
        F.append(h)
    if r.random()<.3: s=g.guard(vs); T.append(s[0]); F.append(s[1])
    prm=['a','b','p']; t=r.random(); x=r.choice(prm if r.random()<.8 else vs)
    if t<.35: y=r.choice(prm); T.append(f'let z = {x} - {y}; u8(1)'); ok=lambda e:e[x]>=e[y]
    elif t<.55: T.append(f'let z = {x} - usize(1); u8(1)'); ok=lambda e:e[x]>=1
    elif t<.8: k=r.choice([3,5,7]); T.append(f'let z = usize({k}) - {x}; u8(1)'); ok=lambda e:e[x]<=k
    elif t<.9: T.append(f'let s = array_span(r); let q = subspan(s, usize(0), {x}); u8(1)'); ok=lambda e:e[x]<=8
    else: T.append(f'let s = array_span(r); read(element(s, {x}))'); ok=lambda e:e[x]<8
    if wrap:
        h,_,t=T[-1].rpartition('; ') if '; ' in T[-1] else ('','',T[-1])
        T[-1]=(h+'; ' if h else '')+f'let w = {t}; continue(i + usize(1));'
        T=['loop (i = usize(0)) { if (i < usize(2)) {']+T+['} else { break u8(1); } }']
    hit=False; bad=None
    for a,b,p in itertools.product((0,1,2,3,5,6,9,20),repeat=3):
        for c in (True,False):
            for d in (True,False):
                e=dict(a=a,b=b,p=p,c=c,d=d)
                try:
                    for h in F: h(e)
                except Ret: continue
                hit=True
                if not ok(e): bad=(a,b,p,c,d); break
            if bad: break
        if bad: break
    src='\n'.join(['sum W { L(usize), R(usize) }']+g.fns+['fn f(r: ref<read,Array<u8,8>>, a: usize, b: usize, p: usize, c: bool, d: bool) -> u8 {\n '+'\n '.join(T)+'\n}','fn main() -> unit { unit }',''])
    return src,('bad' if bad else 'good' if hit else 'nohit'),bad
def check(cc,src):
    q=subprocess.run([cc,'--check','/dev/stdin'],input=src.encode(),capture_output=True); t=(q.stdout+q.stderr).decode(errors='replace')
    if q.returncode==0: return 'OK'
    if q.returncode<0 or 'Sanitizer' in t: return 'CRASH'
    return t[t.find('[')+1:t.find(']')] if '[' in t else 'FAIL'
SRC={}
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); ccs=sys.argv[3:]; t0=time.time(); lim=float(os.environ.get('SEC','50'))
    if b==a+1: print(gen(a)[0],gen(a)[1:]); sys.exit()
    def one(s):
        if time.time()-t0>lim: return None
        src,k,w=gen(s); SRC[s]=src.split('W {',1)[1]+(' callee' if any('return' in x for x in src.split('\n') if x.startswith('fn g')) else ''); return s,k,[check(c,src) for c in ccs],len(src)
    with ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex: R=[x for x in ex.map(one,range(a,b)) if x]
    print('ran',len(R))
    for i,c in enumerate(ccs):
        print('  shapes OK',{w:sum(1 for a,k,v,_ in R if v[i]=='OK' and w in SRC[a]) for w in ('break u8(0)','continue(i + usize(1)); };','callee','match','loop','g0(','subspan','%')}); n=collections.Counter((k,v[i]) for _,k,v,_ in R); print('==',c)
        for (k,v),m in n.most_common(): print('  ',m,k,v)
        fa=sorted((l,s) for s,k,v,l in R if k=='bad' and v[i]=='OK'); print('  FALSEACCEPT',len(fa),[s for _,s in fa[:12]],'CRASH',[s for s,k,v,_ in R if v[i]=='CRASH'][:5])
