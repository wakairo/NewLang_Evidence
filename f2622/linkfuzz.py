"""linkfuzz.py NEWLANGC SEED N [JOBS]: random programs over three linked nodes, with `unchecked ref_from_ptr`, checked refs, writes, loops,
branches and calls, against an interpreter. FALSE = accepted, though a checked operation or a number is wrong when it runs and no author's
promise was broken before. WRONG = the C gives another value or a sanitizer stops it."""
import random,subprocess,sys,tempfile,collections,re,os
from concurrent.futures import ThreadPoolExecutor
S='s: ref<read,LifetimeDomain>'
class Bad(Exception): pass
class Broken(Exception): pass
class Assert(Exception): pass
class G:
    def __init__(g,seed):
        g.r=random.Random(seed); g.n=0; g.funcs=[]; g.two=g.r.random()<.25; g.dead=g.r.choice([None,None,None,1,1,2])
    def nm(g,p): g.n+=1; return f'{p}{g.n}'
    # env: dict kind->list of names;  statements are tuples
    def opt(g,e):
        c=[('none',)]
        if e['p']: c+=[('some',g.r.choice(e['p']))]*3
        if e['o']: c+=[('o',g.r.choice(e['o']))]*2
        return g.r.choice(c)
    def block(g,e,d,size):
        e={k:list(v) for k,v in e.items()}; out=[]
        for _ in range(size):
            k=g.r.random(); R=g.r
            if k<.22 and e['p']:
                m=R.choice(['u','u','u','r','w']); x=g.nm('r'); out.append(('ref',x,m,R.choice(e['p']))); e['w' if m=='w' else 'r'].append(x)
            elif k<.40 and e['r']+e['w']:
                x=g.nm('v'); out.append(('readk',x,R.choice(e['r']+e['w']))); e['v'].append(x)
            elif k<.52 and e['r']+e['w']:
                x=g.nm('o'); out.append(('readn',x,R.choice(e['r']+e['w']))); e['o'].append(x)
            elif k<.60 and e['w']: out.append(('storek',R.choice(e['w']),R.randrange(12)))
            elif k<.64 and e['w']: out.append(('storen',R.choice(e['w']),g.opt(e)))
            elif k<.74 and e['v']:
                x=g.nm('v'); z=R.random()
                if z<.05: out.append(('sub',x,R.choice([9,12]),R.choice(e['v'])))
                elif z<.5 or not e['r']+e['w']: out.append(('gsub',x,R.choice([1,3,5,9]),R.choice(e['v'])))
                else: out.append(('again',x,R.choice([1,3,5,9]),R.choice(e['r']+e['w']),R.choice(e['w']) if e['w'] and R.random()<.5 else None,R.randrange(12)))
                e['v'].append(x)
            elif k<.84 and e['v'] and d:
                out.append(('if',R.choice(e['v']),R.choice([1,2,4,6,10]),g.block(e,d-1,R.randint(1,3)),g.block(e,d-1,R.randint(0,2))))
            elif k<.88 and len(e['p'])>1 and e['v']:
                x=g.nm('p'); out.append(('pick',x,R.choice(e['v']),R.randrange(8),R.choice(e['p']),R.choice(e['p']))); e['p'].append(x)
            elif k<.92 and e['o'] and d:
                x=g.nm('p'); out.append(('match',R.choice(e['o']),x,g.block(dict(e,p=e['p']+[x]*3),d-1,R.randint(1,3))))
            elif k<.935 and d and e['p']:
                x,c,y,q,i=[g.nm(a) for a in 'pcrqj']; out.append(('last',x,c,R.choice(e['p']),R.randint(1,4),y,q,i,R.choice('uuur'))); e['p']+=[x,x]
            elif k<.965 and d and e['p']:
                c,i,x=g.nm('c'),g.nm('j'),g.nm('p'); y=g.nm('r')
                b=g.block(dict(e,p=e['p']+[x]*3,r=e['r']+[y]*3,v=e['v']+[i]),d-1,R.randint(1,4)); q=g.nm('v')
                out.append(('loop',q,c,i,x,y,R.randint(2,5),g.opt(e),R.choice('uuur'),b)); e['v'].append(q)
            elif g.funcs and e['p']:
                f=R.choice(g.funcs); x=g.nm('v'); 
                a=[]
                for t in f[1]:
                    L=e['p'] if t=='p' else e['r']
                    if not L: break
                    a.append(R.choice(L))
                else: out.append(('call',x,f[0],a)); e['v'].append(x)
        return out
    def make(g):
        for i in range(g.r.randint(0,3)):
            sig=[g.r.choice('ppr') for _ in range(g.r.randint(1,2))]; A=[g.nm('a') for _ in sig]; e=dict(p=[a for a,t in zip(A,sig) if t=='p'],r=[a for a,t in zip(A,sig) if t=='r'],w=[],o=[],v=[])
            b=g.block(e,2,g.r.randint(2,5)); g.funcs.append((f'f{i}',sig,A,b))
        e=dict(p=['n0','n1','n2'],r=[],w=[],o=[],v=['m']); g.main=g.block(e,3,g.r.randint(4,9))
        return g
    def text(g,expect):
        L=['struct L { next: Option<ptr<L>>, k: u8 }']
        for n,sig,A,b in g.funcs:
            L.append(f'fn {n}('+', '.join(f'{a}: '+('ptr<L>' if t=='p' else 'ref<read,L>') for a,t in zip(A,sig))+f', {S}) -> u8 {{ '+show(b)+last(b)+' }')
        def free(x,d): return f'let {x}e = loan_exclusive_read({d}) {{ |z| destroy({x}, z) }}; let {x}f = erase_slot<L>({x}e);'
        dn=['d','d','e' if g.two else 'd']
        def nest(i):
            if i==3:
                use=f"let m = loan_read(d) {{ |s| {show(g.main,'m0')}{last(g.main)} }}; "+(f'assert(m == u8({expect}));' if expect is not None else 'm;')
                return (free(f'n{g.dead}',dn[g.dead]) if g.dead else '')+use+''.join(free(f'n{q}',dn[q]) for q in(2,1,0) if q!=g.dead)+('finalize_domain(e);' if g.two else '')+'finalize_domain(d); deallocate(h2, n2f); deallocate(h1, n1f); deallocate(h0, n0f);'
            nx='Option<ptr<L>>::None' if i==0 else f'Option<ptr<L>>::Some(n{i-1})'
            un=''.join(free(f'n{j}','d') for j in range(i))+('finalize_domain(e);' if g.two else '')+'finalize_domain(d);'+''.join(f' deallocate(h{j}, n{j}f);' for j in range(i))
            return f'match try_allocate_one<L>() {{ None => {{ {un} }}, Some(g{i}) => {{ let OneBacking {{ allocation: h{i}, raw: y{i} }} = g{i}; let t{i} = into_slot<L>(y{i}); let n{i} = loan_read({dn[i]}) {{ |s| initialize(t{i}, L {{ next: {nx}, k: u8({2*i+1}) }}, s) }};\n{nest(i+1)} }}, }}'
        L.append(f"fn work(m0: u8) -> unit {{ let d = lifetime_domain(); {'let e = lifetime_domain();' if g.two else ''} {nest(0)} }}\nfn main() -> unit {{ work(u8(3)); unit }}")
        return '\n'.join(L)+'\n'
def last(b):
    for s in reversed(b):
        if s[0] in('readk','sub','gsub','again','loop','call'): return s[1]
    return 'u8(0)'
def so(o): return {'none':'Option<ptr<L>>::None','some':f'Option<ptr<L>>::Some({o[-1]})','o':o[-1]}[o[0]]
def show(b,m=None):
    q=''
    if m: q=f'let m = {m}; '
    for s in b:
        k=s[0]
        if k=='ref': q+=f"let {s[1]} = "+{'u':'unchecked ref_from_ptr(read','r':'ref_from_ptr(read','w':'ref_from_ptr(write'}[s[2]]+f', {s[3]}, s); '
        elif k=='readk': q+=f'let {s[1]} = read({s[2]}@k); '
        elif k=='readn': q+=f'let {s[1]} = read({s[2]}@next); '
        elif k=='storek': q+=f'store({s[1]}@k, u8({s[2]})); '
        elif k=='storen': q+=f'store({s[1]}@next, {so(s[2])}); '
        elif k=='sub': q+=f'let {s[1]} = u8({s[2]}) - {s[3]}; '
        elif k=='gsub': q+=f'let {s[1]} = if ({s[3]} < u8({s[2]+1})) {{ u8({s[2]}) - {s[3]} }} else {{ u8(0) }}; '
        elif k=='again':
            t='z'+s[1]; q+=f"let {t} = read({s[3]}@k); let {s[1]} = if ({t} < u8({s[2]+1})) {{ {f'store({s[4]}@k, u8({s[5]})); ' if s[4] else ''}let y{t} = read({s[3]}@k); u8({s[2]}) - y{t} }} else {{ u8(0) }}; "
        elif k=='if': q+=f'if ({s[1]} < u8({s[2]})) {{ {show(s[3])}unit }} else {{ {show(s[4])}unit }}; '
        elif k=='pick': q+=f'let {s[1]} = if ({s[2]} < u8({s[3]})) {{ {s[4]} }} else {{ {s[5]} }}; '
        elif k=='match': q+=f'match {s[1]} {{ None => {{ unit }}, Some({s[2]}) => {{ {show(s[3])}unit }}, }}; '
        elif k=='loop':
            _,v,c,i,x,y,lim,o,mode,bb=s
            q+=f"let {v} = loop ({c} = {so(o)}, {i} = u8(0)) {{ match {c} {{ None => {{ break {i}; }}, Some({x}) => {{ if ({i} < u8({lim})) {{ let {y} = {'unchecked ' if mode=='u' else ''}ref_from_ptr(read, {x}, s); {show(bb)}continue(read({y}@next), {i} + u8(1)); }} else {{ break {i}; }} }}, }} }}; "
        elif k=='last':
            _,x,c,a,lim,y,n,i,mode=s
            q+=f"let {x} = loop ({c} = {a}, {i} = u8(0)) {{ let {y} = {'unchecked ' if mode=='u' else ''}ref_from_ptr(read, {c}, s); match read({y}@next) {{ None => {{ break {c}; }}, Some({n}) => {{ if ({i} < u8({lim})) {{ continue({n}, {i} + u8(1)); }} else {{ break {c}; }} }}, }} }}; "
        elif k=='call': q+=f"let {s[1]} = {s[2]}({', '.join(s[3])}, s); "
    return q
class I:
    def __init__(z,g): z.g=g; z.F={f[0]:f for f in g.funcs}; z.N=[[None,1],[0,3],[1,5]]; z.live=[1,g.dead!=1,g.dead!=2]; z.dom=['d','d','e' if g.two else 'd']; z.steps=0; z.broken=False; z.fault=None
    def run(z):
        e={'n0':0,'n1':1,'n2':2,'m':3}; r=z.block(z.g.main,e); return r
    def hit(z,why):
        if not z.fault and not z.broken: z.fault=why
        raise Bad(why)
    def o(z,o,e): return None if o[0]=='none' else e[o[1]]
    def ref(z,p,mode):
        ok=z.live[p] and z.dom[p]=='d'
        if ok: return p
        if mode=='u': z.broken=True; raise Broken
        z.hit('ref')
    def block(z,b,env):
        e=dict(env)
        for s in b:
            z.steps+=1
            k=s[0]
            if k=='ref': e[s[1]]=z.ref(e[s[3]],s[2])
            elif k=='readk': e[s[1]]=z.N[e[s[2]]][1]
            elif k=='readn': e[s[1]]=z.N[e[s[2]]][0]
            elif k=='storek': z.N[e[s[1]]][1]=s[2]
            elif k=='storen': z.N[e[s[1]]][0]=z.o(s[2],e)
            elif k=='sub':
                v=s[2]-e[s[3]]
                if v<0: z.hit('sub')
                e[s[1]]=v
            elif k=='gsub': e[s[1]]=max(0,s[2]-e[s[3]])
            elif k=='again':
                e[s[1]]=0
                if z.N[e[s[3]]][1]<=s[2]:
                    if s[4]: z.N[e[s[4]]][1]=s[5]
                    v=s[2]-z.N[e[s[3]]][1]
                    if v<0: z.hit('sub')
                    e[s[1]]=v
            elif k=='if': z.block(s[3] if e[s[1]]<s[2] else s[4],e)
            elif k=='pick': e[s[1]]=e[s[4]] if e[s[2]]<s[3] else e[s[5]]
            elif k=='match':
                if e[s[1]] is not None: z.block(s[3],dict(e,**{s[2]:e[s[1]]}))
            elif k=='loop':
                _,v,c,i,x,y,lim,o,mode,bb=s; cur=z.o(o,e); n=0
                while cur is not None and n<lim:
                    p=z.ref(cur,mode); z.block(bb,dict(e,**{x:cur,y:p,i:n})); cur=z.N[p][0]; n+=1
                e[v]=n
            elif k=='last':
                _,x,c,a,lim,y,n,i,mode=s; cur=e[a]; m=0
                while True:
                    p=z.ref(cur,mode); nx=z.N[p][0]
                    if nx is None or m>=lim: break
                    cur=nx; m+=1
                e[x]=cur
            elif k=='call':
                f=z.F[s[2]]; z.depth=getattr(z,'depth',0)+1; e[s[1]]=z.block(f[3],dict(zip(f[2],[e[a] for a in s[3]]))); z.depth-=1
        l=last(b); return 0 if l=='u8(0)' else e[l]
def one(a):
    N,seed=a; g=G(seed).make(); z=I(g); val=None
    try: val=z.run(); st='good'
    except Bad: st='bad'
    except Broken: st='broken'
    t=g.text(val); D=tempfile.mkdtemp(prefix='lf',dir='/tmp/lf'); f=f'{D}/a.nl'; open(f,'w').write(t)
    p=subprocess.run([N,f],capture_output=True,text=True); out=None; uses='unchecked' in t
    if p.returncode==0:
        if st=='broken' and ('vouches' not in p.stdout or getattr(z,'depth',0) and 'relies on it' not in p.stdout): out=('NOREC',seed,'',f)
        elif st=='bad': out=('FALSE',seed,z.fault,f)
        elif st=='good':
            open(D+'/a.c','w').write(p.stdout); q=subprocess.run(['gcc','-std=c17','-O0','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all',D+'/a.c','-o',D+'/a'],capture_output=True,text=True)
            if q.returncode: out=('BADC',seed,q.stderr[:300],f)
            else:
                q=subprocess.run([D+'/a'],capture_output=True,text=True)
                if q.returncode: out=('WRONG',seed,q.stderr[:300],f)
    code=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); code=code[1] if code else '-'
    if 'INTERNAL' in code or p.returncode not in(0,3): out=('INTERNAL',seed,code,f)
    if not out: subprocess.run(['/usr/bin/env','rm','-r',D])
    return st,p.returncode==0,'relies on it' in p.stdout,code,out
if __name__=='__main__':
    os.makedirs('/tmp/lf',exist_ok=True); N,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=collections.Counter(); K=collections.Counter(); bad=0
    with ThreadPoolExecutor(int(sys.argv[4]) if len(sys.argv)>4 else 4) as x:
        for st,ok,rel,code,out in x.map(one,((N,s*1000000+i) for i in range(n))):
            C[st,'taken' if ok else 'refused','relies' if rel else '']+=1
            if not ok: K[st,code]+=1
            if out: bad+=1; print(*out) if bad<15 else None
    for k,v in sorted(C.items()): print(*k,v)
    print(K.most_common(25)); print('problems',bad)
