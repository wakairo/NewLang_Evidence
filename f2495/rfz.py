# 範囲の事実の乱数。書換え（局所、field、別名、関数）、loop、合流、結果で運ぶ確認、subspan を混ぜ、
# 受理したプログラムを Python の評価器で多数の入力に対して実行し、範囲外・あふれ・負の差を探す。
import random,itertools,collections,os,sys,re
from lib import run,F,A,cf
MAX=2**64-1; N=int(os.environ.get('N','4'))
class Viol(Exception): pass
class Ret(Exception): pass
PRE=f"""struct P {{ fa: usize, fb: usize }}
fn put(w: ref<write,usize>, v: usize) -> unit {{ store(w, v) }}
fn putif(w: ref<write,usize>, v: usize, on: bool) -> unit {{ if (on) {{ store(w, v); return unit; }} else {{ unit }}; unit }}
fn get(w: ref<read,usize>) -> usize {{ read(w) }}
fn same(v: usize) -> usize {{ v }}
fn low(v: usize, w: usize) -> usize {{ if (v < w) {{ v }} else {{ w }} }}
fn pick(on: bool, v: usize, w: usize) -> usize {{ if (on) {{ return v; }} else {{ unit }}; w }}
fn below(v: usize, w: usize) -> bool {{ v < w }}
fn some(v: usize, w: usize) -> Option<usize> {{ if (v < w) {{ Option<usize>::Some(v) }} else {{ Option<usize>::None }} }}
"""
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.k=0; s.cells=[]; s.nl=0
    def f(s,p): s.k+=1; return f'{p}{s.k}'
    def const(s):
        c=s.r.choice((0,1,1,2,3,N-1,N,N,N+1)); return f'usize({c})',lambda e:c
    # value sources: let-able expression
    def atom(s,sc):
        r=s.r
        if r.random()<.2: return s.const()
        v=r.choice(sc['v'][-5:] if r.random()<.6 else sc['v']); return v,lambda e:e[v]
    def readcell(s,sc):
        c=s.r.choice(s.cells)
        if c in('p@fa','p@fb'): return s.r.choice((c,f'loan_read({c}) {{ |w| read(w) }}')) if s.r.random()<.9 else f'loan_read({c}) {{ |w| get(w) }}',lambda e:e[c]
        return s.r.choice((c,f'loan_read({c}) {{ |w| read(w) }}',f'loan_read({c}) {{ |w| get(w) }}')),lambda e:e[c]
    def opnd(s,sc): return s.readcell(sc) if s.r.random()<.35 else s.atom(sc)
    def cond(s,sc,d=0):
        r=s.r
        if d<1 and r.random()<.3:
            a,fa=s.cond(sc,1); b,fb=s.cond(sc,1); o=r.choice(('&&','||'))
            if ' && ' in a+b or ' || ' in a+b: return a,fa
            return f'{a} {o} {b}',(lambda e:fa(e) and fb(e)) if o=='&&' else (lambda e:fa(e) or fb(e))
        if sc['b'] and r.random()<.2:
            b=r.choice(sc['b']); return b,lambda e:e[b]
        a,fa=s.simple(sc); b,fb=s.simple(sc); o=r.choice(('<','<','<=','<=','==','!=','>','>='))
        import operator as O
        g={'<':O.lt,'<=':O.le,'==':O.eq,'!=':O.ne,'>':O.gt,'>=':O.ge}[o]
        return f'{a} {o} {b}',lambda e:g(fa(e),fb(e))
    def simple(s,sc):
        if s.r.random()<.35:
            c=s.r.choice(s.cells); return c,lambda e:e[c]
        return s.atom(sc)
    def let(s,sc):
        r=s.r; v=s.f('v'); t=r.randrange(11); a,fa=s.atom(sc); b,fb=s.atom(sc)
        if t<=2: x,g=s.readcell(sc)
        elif t==3: x,g=a,fa
        elif t==4: x,g=f'same({a})',fa
        elif t==5:
            x=f'low({a}, {b})'; g=lambda e:min(fa(e),fb(e))
        elif t==6:
            x=f'pick(on, {a}, {b})'; g=lambda e:fa(e) if e['on'] else fb(e)
        elif t==7:
            c,fc=s.cond(sc); x=f'if ({c}) {{ {a} }} else {{ {b} }}'; g=lambda e:fa(e) if fc(e) else fb(e)
        elif t==8:
            # guarded sum / difference
            if r.random()<.5:
                bd=r.choice((f'usize({N})',a)); 
                x=f'if ({b} <= {a}) {{ {a} - {b} }} else {{ usize(0) }}'; g=lambda e:fa(e)-fb(e) if fb(e)<=fa(e) else 0
            else:
                x=f'if ({a} <= usize({N}) && {b} <= usize({N})) {{ {a} + {b} }} else {{ usize(0) }}'; g=lambda e:fa(e)+fb(e) if fa(e)<=N and fb(e)<=N else 0
        elif t==9 and r.random()<.12:
            o=r.choice('+-'); x=f'{a} {o} {b}'
            def g(e):
                z=fa(e)+fb(e) if o=='+' else fa(e)-fb(e)
                if not 0<=z<=MAX: raise Viol('arith')
                return z
        else:
            q=s.f('q'); x=f'match some({a}, {b}) {{ None => {{ usize(0) }}, Some({q}) => {{ {q} }}, }}'; g=lambda e:fa(e) if fa(e)<fb(e) else 0
        if r.random()<.12:
            c,fc=s.cond(sc); w=s.f('b'); sc['b'].append(w)
            def h(e): e[w]=fc(e)
            return f'let {w} = {c};',h
        sc['v'].append(v)
        def h(e): e[v]=g(e)
        return f'let {v} = {x};',h
    def write(s,sc):
        r=s.r; c=r.choice(s.cells); a,fa=s.atom(sc); m=r.randrange(5)
        if m==0 and s.cells[-1]=='p@fb':
            b,fb=s.atom(sc)
            def h(e): x,y=fa(e),fb(e); e['p@fa'],e['p@fb']=x,y
            return f'loan_write(p) {{ |w| store(w, P {{ fa: {a}, fb: {b} }}) }};',h
        if m==1:
            def h(e):
                if e['on']: e[c]=fa(e)
            return f'loan_write({c}) {{ |w| putif(w, {a}, on) }};',h
        def h(e): e[c]=fa(e)
        if m==2: return f'loan_write({c}) {{ |w| put(w, {a}) }};',h
        if m==3 and '@' in c: return f"loan_write(p) {{ |w| store(w@{c[2:]}, {a}) }};",h
        return f'loan_write({c}) {{ |w| store(w, {a}) }};',h
    def use(s,sc):
        r=s.r; a,fa=s.simple(sc); t=r.randrange(4)
        if t<=1:
            z=s.f('z')
            def h(e):
                if fa(e)>=N: raise Viol('elem')
            return f'let {z} = loan_read(a) {{ |r| read(element(array_span(r), {a})) }};',h
        b,fb=s.atom(sc); c,fc=s.atom(sc); z=s.f('z')
        inner=f'read(element(t, {c}))' ; guard=r.random()<.6
        if guard: inner=f'if ({c} < len(t)) {{ {inner} }} else {{ u8(0) }}'
        two=r.random()<.3; d,fd=s.atom(sc)
        pre=f'let t = subspan(array_span(r), {a}, {b});'
        if two: pre=f'let t0 = subspan(array_span(r), {a}, {b}); let t = subspan(t0, usize(0), {d});'
        def h(e):
            if fa(e)+fb(e)>N: raise Viol('sub')
            L=fb(e)
            if two:
                if fd(e)>L: raise Viol('sub2')
                L=fd(e)
            if fc(e)>=L and not guard: raise Viol('selem')
        return f'let {z} = loan_read(a) {{ |r| {pre} {inner} }};',h
    def guarded(s,sc,d):
        # 確認 -> 間の文 -> 使用。使用は確認した物か、その写し・読み直し
        r=s.r; sc={'v':list(sc['v']),'b':list(sc['b'])}; pre=[]; Lx=[]
        kind=r.randrange(4); cell=r.random()<.55
        if cell: c=r.choice(s.cells); ge=lambda e:e[c]; a=c
        else: a=r.choice(sc['v']); av=a; ge=lambda e:e[av]
        def mid():
            L=[s.stmt(sc,d+1) for _ in range(r.choice((0,1,1,2)))]
            if cell and r.random()<.35:
                q,fq=s.atom(sc)
                def h(e): e[c]=fq(e)
                L.append((f'loan_write({c}) {{ |w| store(w, {q}) }};',h))
            return L
        def again():
            if r.random()<.5: return a,ge
            v=s.f('v'); 
            def h(e): e[v]=ge(e)
            sc['v'].append(v); Lx.append((f'let {v} = {a};',h)); return v,lambda e:e[v]
        if kind<=1:
            g=f'{a} < usize({N})'; fg=lambda e:ge(e)<N
            if r.random()<.3:
                b,fb=s.atom(sc); g=f'{a} < {b} && {b} <= usize({N})'; fg=lambda e:ge(e)<fb(e)<=N
            Lx+=mid(); x,fx=again(); z=s.f('z')
            def h(e):
                if fx(e)>=N: raise Viol('elem')
            Lx.append((f'let {z} = loan_read(a) {{ |r| read(element(array_span(r), {x})) }};',h))
        elif kind==2:
            b,fb=s.atom(sc); q=s.f('n'); g=f'{a} <= {b} && {b} <= usize({N})'; fg=lambda e:ge(e)<=fb(e)<=N
            Lx+=mid(); 
            def h0(e):
                e[q]=fb(e)-ge(e)
                if e[q]<0: raise Viol('sub')
            Lx.append((f'let {q} = {b} - {a};',h0)); Lx+=mid(); sc['v'].append(q); x,fx=again(); z=s.f('z'); i=r.choice(sc['v'])
            def h(e):
                if fx(e)+e[q]>N: raise Viol('span')
                if e[i]<e[q] and fx(e)+e[i]>=N: raise Viol('elem')
            Lx.append((f'let {z} = loan_read(a) {{ |r| let t = subspan(array_span(r), {x}, {q}); if ({i} < {q}) {{ let o = {x} + {i}; read(element(array_span(r), o)) }} else {{ u8(0) }} }};',h))
        else:
            b,fb=s.atom(sc); q=s.f('n'); g=f'{a} <= usize({N})'; fg=lambda e:ge(e)<=N
            def h0(e):
                e[q]=N-ge(e)
                if e[q]<0: raise Viol('sub')
            Lx+=mid(); Lx.append((f'let {q} = usize({N}) - {a};',h0)); Lx+=mid(); x,fx=again(); z=s.f('z')
            def h(e):
                if fb(e)<=e[q] and fx(e)+fb(e)>N: raise Viol('span')
            Lx.append((f'let {z} = if ({b} <= {q}) {{ loan_read(a) {{ |r| let t = subspan(array_span(r), {x}, {b}); u8(0) }} }} else {{ u8(0) }};',h))
        body=' '.join(x for x,_ in Lx)
        def H(e):
            if fg(e):
                for _,h in Lx: h(e)
        m=r.random()
        if m<.2:
            w=s.f('b')
            def H2(e): e[w]=fg(e); H(e)
            return f'let {w} = {g}; if ({w}) {{ {body} unit }} else {{ unit }};',H2
        if m<.35 and not cell and kind<=1 and '&&' not in g:
            w=s.f('b'); return f'let {w} = below({a}, usize({N})); if ({w}) {{ {body} unit }} else {{ unit }};',H
        return f'if ({g}) {{ {body} unit }} else {{ unit }};',H
    def block(s,sc,n,d):
        L=[]; sc={'v':list(sc['v']),'b':list(sc['b'])}
        for _ in range(n): L.append(s.stmt(sc,d))
        def h(e):
            for _,g in L: g(e)
        return ' '.join(x for x,_ in L)+' unit',h
    def stmt(s,sc,d):
        r=s.r; t=r.random()
        if d<3 and r.random()<.35: return s.guarded(sc,d)
        if d<3 and t<.36:
            c,fc=s.cond(sc); A_,ga=s.block(sc,r.randint(1,3),d+1); m=r.random()
            if m<.25:
                # early return on failure
                def h(e):
                    if not fc(e): raise Ret
                    
                if s.nl==0: return f'if ({c}) {{ unit }} else {{ return u8(0); }};',h
            if m<.35:
                def h(e):
                    if not fc(e): raise Ret
                return f'assert({c});',h
            B_,gb=s.block(sc,r.randint(0,1),d+1)
            return f'if ({c}) {{ {A_} }} else {{ {B_} }};',lambda e:(ga if fc(e) else gb)(e)
        if d<3 and s.nl==0 and t<.48:
            s.nl+=1; w=s.f('i'); n=r.choice((1,2,3)); sc2={'v':sc['v']+[w],'b':sc['b']}; B_,gb=s.block(sc2,r.randint(1,4),d+1); s.nl-=1
            def h(e):
                for i in range(n): e[w]=i; gb(e)
            return f'loop ({w} = usize(0)) {{ if ({w} < usize({n})) {{ {B_[:-5]} continue({w} + usize(1)); }} else {{ break unit; }} }};',h
        if t<.68: return s.let(sc)
        if t<.82: return s.write(sc)
        return s.use(sc) if r.random()<.05 else s.let(sc)
    def build(s):
        r=s.r; sc={'v':['i','j','k'],'b':['on']}; pre=''; init=[]
        for c in ('c0','c1')[:r.randint(1,2)]:
            v=r.choice(sc['v']); pre+=f'let {c} = {v}; '; init.append((c,v)); s.cells.append(c)
        if r.random()<.6:
            x,y=r.choice(sc['v']),r.choice(sc['v']); pre+=f'let p = P {{ fa: {x}, fb: {y} }}; '; init+=[('p@fa',x),('p@fb',y)]; s.cells+=['p@fa','p@fb']
        b,g=s.block(sc,r.randint(1,5),0)
        def ev(i,j,k,on):
            e={'i':i,'j':j,'k':k,'on':on}
            for c,v in init: e[c]=e[v]
            try: g(e)
            except Ret: pass
        arr=f"Array<u8,{N}>{{{', '.join(f'u8({q})' for q in range(N))}}}"
        a1=[r.choice((0,1,2,N,N+1)) for _ in range(3)]
        src=PRE+f"fn f(i: usize, j: usize, k: usize, on: bool) -> u8 {{ let a = {arr}; {pre}{b[:-5]} u8(1) }}\nfn main() -> unit {{ let r = f(usize({a1[0]}), usize({a1[1]}), usize({a1[2]}), {r.choice(('true','false'))}); unit }}\n"
        return src,ev
VS=(0,1,2,3,N-1,N,N+1,MAX-1,MAX)
def viol(ev,seed):
    r=random.Random(seed^77)
    for i,j,k,on in itertools.product(sorted(set(VS)),sorted(set(VS)),(0,1,N-1,N,MAX),(True,False)):
        try: ev(i,j,k,on)
        except Viol as x: return (i,j,k,on,str(x))
    return None
def job(seed):
    src,ev=G(seed).build(); p=f'/tmp/w/r/r{os.getpid()}.nl'; open(p,'w').write(src)
    r=run([os.environ.get('NC',F),'--check',p]); m=re.search(r'error\((\w+)\)\[([\w-]+)\]',r.stderr); c=m.group(1)+' '+m.group(2) if m else r.stderr[-80:]
    if r.returncode==0:
        v=viol(ev,seed); return seed,'FALSE' if v else 'ok',str(v) if v else ''
    if r.returncode!=3 or 'Sanitizer' in r.stderr or 'runtime error' in r.stderr or 'INTERNAL' in c: return seed,'CRASH',c
    if 'semantic' in c and viol(ev,seed) is None: return seed,'safe-semantic',c.split()[1]
    return seed,'rej',c
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    with cf.ProcessPoolExecutor(4) as ex: R=list(ex.map(job,range(a,b),chunksize=32))
    for k,v in collections.Counter(x[1:] if x[1]!='FALSE' else ('FALSE',) for x in R).most_common(18): print(v,*k)
    print('FALSE',[x for x in R if x[1]=='FALSE'][:8]); print('CRASH',[x for x in R if x[1]=='CRASH'][:5])
