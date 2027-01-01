"""sumptr.py NEWLANGC SEED N [JOBS]: random programs that carry `ptr` inside sums (#2662), against an interpreter.
Roots live in one or two Domains and can end between two uses. FALSE = accepted, though some input reads an ended root or uses the wrong
Domain. WRONG = the C gives another value or a sanitizer stops it. REFUSED of a good program is counted by its diagnostic."""
import random,subprocess,sys,tempfile,collections,re,os,shutil
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
KINDS=('own','option','result','nested','two')
class G:
    def __init__(g,seed):
        g.r=random.Random(seed); g.n=0; g.kind=g.r.choice(KINDS); g.prod=g.r.random()<.4; g.two=g.r.random()<.25; g.count=g.r.choice([2,2,3]); g.fn=g.r.random()<.5
        g.dom=['d','d','e' if g.two else 'd']
        if g.two and g.count==2: g.dom[1]='e'
        g.dead=set(); e=dict(p=[f'n{i}' for i in range(g.count)],c=[],v=['m']); g.body=g.block(e,2,g.r.randint(4,9),True)
    def nm(g,p): g.n+=1; return f'{p}{g.n}'
    def val(g,e):
        z=g.r.random()
        if z<.15: return ('nil',)
        if z<.3: return ('num',g.r.randrange(9))
        if z<.45 and e['c']: return ('c',g.r.choice(e['c']))
        return ('ptr',g.r.choice(e['p']))
    def cond(g,e): return (g.r.choice(e['v']),g.r.randint(1,9))
    def block(g,e,d,size,top=False):
        e={k:list(v) for k,v in e.items()}; out=[]; R=g.r
        for _ in range(size):
            k=R.random()
            if k<.2: x=g.nm('c'); out.append(('mk',x,g.val(e),R.random()<.3)); e['c'].append(x)
            elif k<.42: x=g.nm('c'); out.append(('pick',x,g.cond(e),g.val(e),g.val(e))); e['c'].append(x)
            elif k<.62 and e['c'] and d:
                x,y=g.nm('p'),g.nm('v'); out.append(('match',y,R.choice(e['c']),x,R.choice(['r','r','w','rw','body']),R.choice('dde' if g.two else 'd'),R.randrange(9),g.block(dict(e,p=e['p']+[x]*3),d-1,R.randint(1,2)))); e['v'].append(y)
            elif k<.70 and e['c'] and d:
                x,p,q=g.nm('c'),g.nm('p'),g.nm('w'); out.append(('swap',x,R.choice(e['c']),p,g.val(dict(e,p=e['p']+[p]*4)),g.val(e))); e['c'].append(x)
            elif k<.78 and d:
                x,i=g.nm('c'),g.nm('j'); q=g.nm('p'); out.append(('loop',x,i,g.val(e),R.randint(1,3),q,g.val(dict(e,p=e['p']+[q]*3)),g.val(e))); e['c'].append(x)
            elif k<.84: y=g.nm('v'); out.append(('read',y,R.choice(e['p']),R.choice('dde' if g.two else 'd'))); e['v'].append(y)
            elif top and len(g.dead)<g.count: i=R.choice([i for i in range(g.count) if i not in g.dead]); g.dead.add(i); out.append(('kill',i))
        return out
    def T(g): return {'own':'X','option':'Option<ptr<T>>','result':'Result<ptr<T>,u8>','nested':'Y','two':'X'}[g.kind]
    def mk(g,v):
        k=g.kind
        if v[0]=='c': return v[1]
        if k in('option','result'):
            T=g.T()
            return {'nil':T+('::None' if k=='option' else '::Err(u8(0))'),'num':T+('::None' if k=='option' else f'::Err(u8({v[-1]}))'),'ptr':T+('::Some' if k=='option' else '::Ok')+f'({v[-1]})'}[v[0]]
        w={'nil':'X::Nil','num':f'X::Num(u8({v[-1]}))','ptr':f'X::Only({v[-1]})'}[v[0]]
        if k=='two' and v[0]=='ptr' and v[1].endswith(('1','3','5')): w=f'X::Other({v[1]})'
        return w if k!='nested' else ('Y::Flat' if v[0]=='nil' else f'Y::Deep({w})')
    def arms(g,c,p,some,none):
        k=g.kind
        if k=='option': return f'match {c} {{ None => {{ {none} }}, Some({p}) => {{ {some} }}, }}'
        if k=='result': z=g.nm('z'); return f'match {c} {{ Err({z}) => {{ {none} }}, Ok({p}) => {{ {some} }}, }}'
        z,y=g.nm('z'),g.nm('y'); i=f'Nil => {{ {none} }}, Num({z}) => {{ {none} }}, Only({p}) => {{ {some} }},'+(f' Other({p}o) => {{ let {p} = {p}o; {some} }},' if k=='two' else '')
        return f'match {c} {{ {i} }}' if k!='nested' else f'match {c} {{ Flat => {{ {none} }}, Deep({y}) => {{ match {y} {{ {i} }} }}, }}'
    def rd(g,p,d): return f'loan_read({d}) {{ |s| let r = ref_from_ptr(read, {p}, s); '+('read(r@k)' if g.prod else 'read(r)')+' }'
    def wr(g,p,d,n): return f'loan_read({d}) {{ |s| let w = ref_from_ptr(write, {p}, s); '+(f'store(w@k, u8({n}))' if g.prod else f'store(w, u8({n}))')+' };'
    def show(g,b):
        q=''
        for s in b:
            k=s[0]
            if k=='mk': w=g.mk(s[2]); q+=f'let {s[1]} = '+(f'same({w})' if s[3] and g.fn else w)+'; '
            elif k=='pick' and g.fn and s[1][-1] in '13579': q+=f'let {s[1]} = choose({s[2][0]} < u8({s[2][1]}), {g.mk(s[3])}, {g.mk(s[4])}); '
            elif k=='pick' and g.fn and s[3][0]=='ptr' and s[4][0]=='nil': q+=f'let {s[1]} = wrap({s[3][1]}, {s[2][0]} < u8({s[2][1]})); '
            elif k=='pick': q+=f'let {s[1]} = if ({s[2][0]} < u8({s[2][1]})) {{ {g.mk(s[3])} }} else {{ {g.mk(s[4])} }}; '
            elif k=='read': q+=f'let {s[1]} = {g.rd(s[2],s[3])}; '
            elif k=='kill': q+=g.free(s[1])
            elif k=='match':
                _,y,c,p,m,d,n,bb=s; some={'r':g.rd(p,d),'w':g.wr(p,d,n)+' u8(1)','rw':f'let o{y} = {g.rd(p,d)}; {g.wr(p,d,n)} o{y}','body':g.show(bb)+'u8(2)'}[m]
                q+=f'let {y} = {g.arms(c,p,some,"u8(7)")}; '
            elif k=='swap': q+=f'let {s[1]} = {g.arms(s[2],s[3],g.mk(s[4]),g.mk(s[5]))}; '
            elif k=='loop':
                _,x,i,a,n,p,some,none=s; c=x+'l'
                q+=f'let {x} = loop ({c} = {g.mk(a)}, {i} = u8(0)) {{ if ({i} >= u8({n})) {{ break {c}; }} else {{ unit }}; let t{x} = {g.arms(c,p,g.mk(some),g.mk(none))}; continue(t{x}, {i} + u8(1)); }}; '
        return q
    def free(g,i): return f'let x{i} = loan_exclusive_read({g.dom[i]}) {{ |z| destroy(n{i}, z) }}; let f{i} = erase_slot<T>(x{i}); '
    def text(g,expect):
        L=['struct T { k: u8, j: u16 }' if g.prod else '']
        if g.kind in('own','nested'): L.append('sum X { Nil, Num(u8), Only(ptr<T>), }')
        if g.kind=='two': L.append('sum X { Nil, Num(u8), Only(ptr<T>), Other(ptr<T>), }')
        if g.kind=='nested': L.append('sum Y { Flat, Deep(X), }')
        if g.fn: L.append(f'fn same(a: {g.T()}) -> {g.T()} {{ a }}')
        if g.fn: L.append(f'fn choose(k: bool, a: {g.T()}, b: {g.T()}) -> {g.T()} {{ if (k) {{ a }} else {{ b }} }}\nfn wrap(p: ptr<T>, k: bool) -> {g.T()} {{ if (k) {{ {g.mk(("ptr","p"))} }} else {{ {g.mk(("nil",))} }} }}')
        ends=''.join(['finalize_domain(d); ','finalize_domain(e); ' if g.two else ''])
        def nest(i):
            if i==g.count:
                l=last(g.body); return g.show(g.body)+''.join(g.free(j) for j in range(i) if j not in g.dead)+ends+''.join(f'deallocate(h{j}, f{j}); ' for j in range(i))+l
            un=''.join(g.free(j) for j in range(i))+ends+''.join(f'deallocate(h{j}, f{j}); ' for j in range(i))
            return f'match try_allocate_one<T>() {{ None => {{ {un} u8(0) }}, Some(g{i}) => {{ let OneBacking {{ allocation: h{i}, raw: y{i} }} = g{i}; let t{i} = into_slot<T>(y{i}); let n{i} = loan_read({g.dom[i]}) {{ |s| initialize(t{i}, {f"T {{ k: u8({2*i+1}), j: u16(5) }}" if g.prod else f"u8({2*i+1})"}, s) }};\n{nest(i+1)} }}, }}'
        L.append(f"fn work(m: u8) -> u8 {{ let d = lifetime_domain(); {'let e = lifetime_domain();' if g.two else ''} {nest(0)} }}\nfn main() -> unit {{ "+''.join(f'let a{m} = work(u8({m})); assert(a{m} == u8({x})); ' for m,x in expect.items())+'unit }')
        t='\n'.join(L)+'\n'
        return t if g.prod else re.sub(r'\bT\b','u8',t)
def last(b):
    for s in reversed(b):
        if s[0] in('read','match'): return s[1]
    return 'm'
class I:
    def __init__(z,g): z.g=g; z.v=[1,3,5]; z.live=[True]*3
    def at(z,p,d):
        if not z.live[p] or z.g.dom[p]!=d: raise Bad
    def val(z,v,e):
        t=v[0]; k=z.g.kind
        if t=='c': return e[v[1]]
        if t=='ptr': return ('p',e[v[1]])
        return None
    def block(z,b,env):
        e=dict(env)
        for s in b:
            k=s[0]
            if k=='mk': e[s[1]]=z.val(s[2],e)
            elif k=='pick': e[s[1]]=z.val(s[3] if e[s[2][0]]<s[2][1] else s[4],e)
            elif k=='read': z.at(e[s[2]],s[3]); e[s[1]]=z.v[e[s[2]]]
            elif k=='kill': z.live[s[1]]=False
            elif k=='match':
                _,y,c,p,m,d,n,bb=s; x=e[c]
                if x is None: e[y]=7; continue
                q=x[1]
                if m=='body': z.block(bb,dict(e,**{p:q})); e[y]=2; continue
                z.at(q,d); old=z.v[q]
                if m!='r': z.v[q]=n
                e[y]=1 if m=='w' else old
            elif k=='swap': x=e[s[2]]; e[s[1]]=z.val(s[5],e) if x is None else z.val(s[4],dict(e,**{s[3]:x[1]}))
            elif k=='loop':
                _,r,i,a,n,p,some,none=s; x=z.val(a,e)
                for _ in range(n): x=z.val(none,e) if x is None else z.val(some,dict(e,**{p:x[1]}))
                e[r]=x
        return e
def one(a):
    N,seed=a; g=G(seed); val={}; st='good'
    for m in range(11):
        z=I(g)
        try: e=z.block(g.body,dict({f'n{i}':i for i in range(g.count)},m=m)); val[m]=e[last(g.body)]
        except Bad: st='bad'; break
    t=g.text({m:val[m] for m in (0,4,8)} if st=='good' else {}); D=tempfile.mkdtemp(dir='/tmp/sp'); f=D+'/a.nl'; open(f,'w').write(t)
    p=subprocess.run([N,f],capture_output=True,text=True); out=None
    ck=subprocess.run([N,'--check',f],capture_output=True,text=True)
    if ck.returncode!=p.returncode: out=('CHECK-DIFFERS',seed,ck.stderr[:200]+p.stderr[:200],f)
    if p.returncode==0:
        if st=='bad': out=('FALSE',seed,'',f)
        else:
            open(D+'/a.c','w').write(p.stdout); q=subprocess.run(['gcc-14','-std=c17','-O1','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all',D+'/a.c','-o',D+'/a'],capture_output=True,text=True)
            if q.returncode: out=('BADC',seed,q.stderr[:300],f)
            else:
                q=subprocess.run([D+'/a'],capture_output=True,text=True)
                if q.returncode: out=('WRONG',seed,q.stderr[:300],f)
    code=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); code=code[1] if code else '-'
    if 'INTERNAL' in code or p.returncode not in(0,3): out=('INTERNAL',seed,p.stderr[:200],f)
    if not out: shutil.rmtree(D)
    return g.kind,st,p.returncode==0,code,out,seed
if __name__=='__main__':
    os.makedirs('/tmp/sp',exist_ok=True); N,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=collections.Counter(); K=collections.defaultdict(list); bad=0
    with ThreadPoolExecutor(int(sys.argv[4]) if len(sys.argv)>4 else 4) as x:
        for kind,st,ok,code,out,seed in x.map(one,((N,s*1000000+i) for i in range(n))):
            C[kind,st,'taken' if ok else 'refused']+=1
            if not ok and st=='good': K[kind,code].append(seed)
            if out: bad+=1; print(*out) if bad<12 else None
    for k,v in sorted(C.items()): print(*k,v)
    for k,v in sorted(K.items()): print(*k,len(v),v[:3])
    print('problems',bad)
