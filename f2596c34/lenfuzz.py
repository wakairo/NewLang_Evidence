"""試作1（結果の数と、引数のspanの長さ）：監査が言う関係を、同じ関数をPythonで動かして確かめる。
usage: lenfuzz.py NEWLANGC 種 本数。嘘の関係が1つでもあれば '!!!'"""
import sys,json,random,subprocess,tempfile,os,collections,itertools
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
class Brk(Exception):
    def __init__(s,v): s.v=v
class Ret(Exception):
    def __init__(s,v): s.v=v
class Cnt(Exception):
    def __init__(s,v): s.v=v
M=2**64
def sub(a,b):
    if a<b: raise Bad
    return a-b
def add(a,b):
    if a+b>=M: raise Bad
    return a+b
def rd(s,i):
    if i>=len(s): raise Bad
    return s[i]
def rem(a,b):
    if b==0: raise Bad
    return a%b
def brk(v): raise Brk(v)
def ret(v): raise Ret(v)
def cnt(*v): raise Cnt(v)
def loop(f,*init):
    v=init
    for _ in range(300):
        try: f(*v); raise AssertionError
        except Cnt as c: v=c.v
        except Brk as b: return b.v
    raise Bad
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.kind=s.r.choice(['n','n','n','o','p'])
    def name(s): s.n+=1; return f'v{s.n}'
    def num(s,V,d=2):
        r=s.r; c=r.random()
        if d==0 or c<.45: return (lambda v:(v,v))(r.choice(V))
        if c<.6: k=r.choice([0,0,1,1,2,3]); return f'usize({k})',str(k)
        if c<.72: x=r.choice('st'); return f'len({x})',f'len({x})'
        a,b=s.num(V,d-1),s.num(V,d-1)
        if c<.84: return f'{{ {a[0]} + {b[0]} }}',f'add({a[1]},{b[1]})'
        if c<.94: return f'{{ {a[0]} - {b[0]} }}',f'sub({a[1]},{b[1]})'
        return f'{{ {a[0]} % {b[0]} }}',f'rem({a[1]},{b[1]})'
    def cond(s,V):
        r=s.r
        if r.random()<.25:
            x,i=r.choice('st'),s.num(V,0); return f'read(element({x}, {i[0]})) == b',f'rd({x},{i[1]})==b'
        a,b=s.num(V,1),(s.num(V,0) if r.random()<.5 else (lambda x:(f'len({x})',f'len({x})'))(r.choice('st'))); o=r.choice(['<','<','<','<=','==','>','>=']); return f'{a[0]} {o} {b[0]}',f'{a[1]}{o}{b[1]}'
    def res(s,V,ends=False):
        r=s.r; a=s.num(V,1)
        if s.kind=='o': return ('Option<usize>::None','None') if r.random()<.35 else (f'Option<usize>::Some({a[0]})',f'(({a[1]}),)')
        if s.kind=='p': b=s.num(V,1); return f'P {{ a: {a[0]}, b: {b[0]} }}',f'({a[1]},{b[1]})'
        return a
    def body(s,V,d,L):
        """式（本体）。L: くり返しの仮引数の数（外は0）"""
        r=s.r; c=r.random()
        if d>0 and c<.5:
            q=s.cond(V); a=s.body(V,d-1,L); b=s.body(V,d-1,L); return f'if ({q[0]}) {{ {a[0]} }} else {{ {b[0]} }}',f'({a[1]} if {q[1]} else {b[1]})'
        if d>0 and c<.62:
            v=s.name(); x=s.num(V); b=s.body(V+[v],d-1,L); return f'let {v} = {x[0]}; {b[0]}',f'(lambda {v}: {b[1]})({x[1]})'
        if L:
            c=r.random()
            if c<.1: x=s.res(V); return f'return {x[0]};',f'ret({x[1]})'
            if c<.5: x=s.res(V); return f'break {x[0]};',f'brk({x[1]})'
            xs=[s.num(V,1) if r.random()<.4 else (lambda v:(f'{v} + usize(1)',f'add({v},1)') if r.random()<.6 else (v,v))(r.choice(s.P[-1])) for _ in range(L)]; return f'continue({", ".join(x[0] for x in xs)});',f'cnt({",".join(x[1] for x in xs)})'
        if d>0 and c<.95:
            k=r.choice([1,1,2]); ps=[s.name() for _ in range(k)]; xs=[s.num(V,1) for _ in ps]; s.P=getattr(s,'P',[])+[ps]; b=s.body(V+ps,r.choice([2,3]),k); s.P.pop()
            return f'loop ({", ".join(f"{p} = {x[0]}" for p,x in zip(ps,xs))}) {{ {b[0]} }}',f'loop(lambda {",".join(ps)}: {b[1]},{",".join(x[1] for x in xs)})'
        return s.res(V)
def prog(seed):
    g=G(seed); b=g.body(['n'],3,0); t={'n':'usize','o':'Option<usize>','p':'P'}[g.kind]
    return g.kind,f'struct P {{ a: usize, b: usize }}\nfn f(s: span<read,u8>, t: span<read,u8>, n: usize, b: u8) -> {t} {{ {b[0]} }}\n',b[1]
def fix(t):
    return t
def one(a):
    k,seed=a; kind,t,py=prog(seed)
    with tempfile.NamedTemporaryFile('w',suffix='.nl',delete=False) as f: f.write(t)
    q=subprocess.run([k,'--audit-summaries',f.name],capture_output=True,text=True); os.unlink(f.name)
    if q.returncode: return seed,'断る '+(q.stderr.split('[')+['?'])[1].split(']')[0],t,0
    rel=[r for l in q.stdout.splitlines() for x in [json.loads(l)] if x.get('function')=='f' for r in x['relations']]
    told=[(r['place'],key,x) for r in rel for key in ('at_most_length','below_length') for x in r.get(key,[])]
    f=eval('lambda s,t,n,b: '+py); S=[(),(0,),(1,),(0,1),(1,0,1),(0,0,0,0),(0,0,1,0,0)]; lie=set()
    for s,u,n,b in itertools.product(S,S,(0,1,2,3,5,9),(0,1)):
        try: v=f(s,u,n,b)
        except Ret as e: v=e.v
        except (Bad,RecursionError): continue
        for p,key,x in told:
            w=v if p=='.' else (None if v is None else v[0]) if kind=='o' else v['ab'.index(p[-1])]
            if w is None: continue
            L=len(s if x=='s' else u)
            if w>L or key=='below_length' and w>=L: lie.add((p,key,x))
    return seed,'!!! '+str(lie) if lie else '合う' if told else '言わない',t,len(told)
if __name__=='__main__':
    k,s,N=sys.argv[1],int(sys.argv[2])*10**7,int(sys.argv[3]); c=collections.Counter(); m=0; ex={}
    with ThreadPoolExecutor(6) as p:
        for seed,w,t,n in p.map(one,((k,s+i) for i in range(N))):
            c[w[:60]]+=1; m+=n; ex.setdefault(w,[]).append((seed,t))
            if w[0]=='!' and c[w[:60]]<3: print(w,seed,t)
    print(c.most_common(14),'言った関係',m,'くり返しの入った合う物',sum('loop' in t for _,t in ex.get('合う',[])))
