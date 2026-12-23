"""Random programs with any number of allocations, and the same with one broken responsibility.
usage: allocfuzz.py BIN START N DIR [neg]
An independent interpreter gives the exact order of requests and releases, for success, for only the
k-th request failing and for the k-th and all later ones failing. Reported: TRACE (native order or count differs),
RC, CC, C17 (CHECK passes, no C), UNSOUND (an accepted program breaks a responsibility), REJECT (a valid one)."""
import random,subprocess,sys,os,itertools
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
class Bad(Exception): pass
class Leave(Exception):
    def __init__(s,k): s.k=k
T={'u8':(1,'u8({v})'),'Node':(16,'Node {{ p: u8({v}), q: usize(3) }}')}
# resources: ('raw',id,type) ('node',id,type,dom) ('dom',id)
class G:
    def __init__(s,r): s.r=r; s.n=itertools.count(); s.ops=0
    def releases(s,D,live):
        """one random valid order"""
        D=list(D); out=[]
        while D:
            ok=[x for x in D if x[0]!='dom' or not any(y[0]=='node' and y[3]==x[1] for y in D)]
            x=s.r.choice(ok); D.remove(x); out.append(('free',x))
        return out
    def subset(s,D,live):
        S={x for x in D if s.r.random()<.35}
        for x in list(S):
            if x[0]=='dom':
                mine={y for y in live if y[0]=='node' and y[3]==x[1]}
                if not mine<=set(D): S.discard(x)
                else: S|=mine
        return S
    def block(s,live,D,depth,loop,term=None):
        """statements that release exactly D of live; loop = set of resources made in this iteration, or None"""
        r=s.r; live=set(live); D=set(D); out=[]
        for _ in range(r.randrange(1,4)):
            s.ops+=1
            k=r.randrange(12) if depth>0 and s.ops<40 else r.randrange(3)
            nodes=sorted(x for x in live if x[0]=='node')
            if k==0 and nodes: out.append(('read',r.choice(nodes)))
            elif k==1 and nodes: out.append(('write',r.choice(nodes),r.randrange(1,9)))
            elif k==2 and D:
                S=s.subset(D,live); out+=s.releases(S,live); D-=S; live-=S
            elif k==3: 
                d=('dom',next(s.n)); out.append(('dom',d)); live.add(d); D.add(d)
            elif 4<=k<=7:
                S=s.subset(D,live); i=next(s.n); t=r.choice(['u8','Node']); doms=sorted(x for x in live if x[0]=='dom' and x not in S)
                own=[]
                kind=r.choice(['raw','node','node'])
                if kind=='raw': R=('raw',i,t)
                elif doms and r.random()<.6: R=('node',i,t,r.choice(doms)[1])
                else: d=('dom',next(s.n)); own=[d]; R=('node',i,t,d[1])
                it=lambda *a: None if loop is None else set(loop)|set(a)
                no=s.block(live,S,depth-1,loop); yes=s.block(live|{R,*own},S|{R,*own},depth-1,it(R,*own))
                out.append(('grant',R,own,r.randrange(1,9),no,yes)); D-=S; live-=S
            elif k==8:
                S=s.subset(D,live); out.append(('if',s.cond(loop),s.block(live,S,depth-1,loop),s.block(live,S,depth-1,loop))); D-=S; live-=S
            elif k==9:
                S=s.subset(D,live); out.append(('match',s.block(live,S,depth-1,loop),s.block(live,S,depth-1,loop))); D-=S; live-=S
            elif k==10 and loop is None:
                out.append(('loop',s.block(live,set(),depth-1,set())))
            elif k==11:
                kind=r.choice(['return','break','continue']) if loop is not None else 'return'
                need=live if kind=='return' else (set(loop) & live) | {x for x in live if x in D and False}
                need=set(need)
                # everything made in this iteration that is live, including domains made by statements
                if kind!='return': need={x for x in live if x not in s.outer}
                out.append(('exit',s.cond(loop),kind,s.releases(need,live)))
        out+=s.releases(D,live)
        return out
    def cond(s,loop): return s.r.choice(['x < u8(3)','n < usize(2)','x == u8(0)']+(['i == usize(1)','i < usize(1)'] if loop is not None else []))
class G2(G):
    outer=frozenset()
    def block(s,live,D,depth,loop,term=None):
        if loop is not None and s.outer is None: s.outer=frozenset(live)
        return super().block(live,D,depth,loop,term)
def gen(seed):
    r=random.Random(seed); g=G(r)
    # outer set for a loop is what was live when the loop began
    old=g.block
    def block(live,D,depth,loop,term=None):
        if loop==set() and not getattr(g,'inl',False):
            g.inl=True; prev=getattr(g,'outer',None); g.outer=frozenset(live)
            try: return old(live,D,depth,loop,term)
            finally: g.inl=False; g.outer=prev
        return old(live,D,depth,loop,term)
    g.outer=frozenset(); g.block=block
    return g.block(set(),set(),r.choice([2,3,4]),None)
def allocs(b): return sum((s[0]=='grant')+sum(allocs(x) for x in s if isinstance(x,list)) for s in b)
def run(b,n,x,w,fails,st):
    st.setdefault('live',{}); 
    def C(c,i): return {'x < u8(3)':x<3,'n < usize(2)':n<2,'x == u8(0)':x==0,'i == usize(1)':i==1,'i < usize(1)':i<1}[c]
    def need(R):
        if R not in st['live']: raise Bad('dead')
    def free(x):
        need(x)
        if x[0]=='dom':
            if any(y[0]=='node' and y[3]==x[1] for y in st['live']): raise Bad('early')
        elif x[0]=='node' and ('dom',x[3]) not in st['live']: raise Bad('dom')
        req=st['live'].pop(x)
        if x[0]!='dom': st['tr'].append(('F',req))
    def B(b,i):
        mine=[]
        for s in b:
            k=s[0]
            if k=='dom': st['live'][s[1]]=0
            elif k=='read': need(s[1])
            elif k=='write': need(s[1])
            elif k=='free': free(s[1])
            elif k=='grant':
                st['q']+=1; q=st['q']
                if fails(q): st['tr'].append(('N',q)); B(s[4],i)
                else:
                    st['tr'].append(('A',q)); st['live'][s[1]]=q
                    for d in s[2]: st['live'][d]=0
                    B(s[5],i)
                    if any(z in st['live'] for z in [s[1],*s[2]]): raise Bad('leak')
            elif k=='if': B(s[2] if C(s[1],i) else s[3],i)
            elif k=='match': B(s[2] if w else s[1],i)
            elif k=='loop':
                for j in range(n):
                    before=set(st['live'])
                    try: B(s[1],j)
                    except Leave as e:
                        if e.k=='return': raise
                        if set(st['live'])!=before: raise Bad('loop-leak')
                        if e.k=='break': break
                    if set(st['live'])!=before: raise Bad('loop-leak')
            elif k=='exit':
                if C(s[1],i):
                    for f in s[3]: B([f],i)
                    if s[2]=='return' and st['live']: raise Bad('return-leak')
                    raise Leave(s[2])
    base=set(st['live'])
    try: B(b,0)
    except Leave: pass
    if st['live']: raise Bad('leak')
def text(b,seed):
    c=itertools.count(); vals={}
    def fr(x):
        if x[0]=='dom': return f"finalize_domain(d{x[1]});"
        if x[0]=='raw': return f"deallocate(a{x[1]}, r{x[1]});"
        k=next(c); i=x[1]
        return f"let e{k} = loan_exclusive_read(d{x[3]}) {{ |z| destroy(p{i}, z) }}; let f{k} = erase_slot<{x[2]}>(e{k}); deallocate(a{i}, f{k});"
    def one(s):
        k=s[0]; q=next(c)
        if k=='dom': return f"let d{s[1][1]} = lifetime_domain();"
        if k=='free': return fr(s[1])
        if k=='read':
            R=s[1]; return f"let k{q} = loan_read(d{R[3]}) {{ |s| let r = ref_from_ptr(read, p{R[1]}, s); {'read(r)' if R[2]=='u8' else 'read(r@p)'} }}; assert(u8(0) < k{q});" if False else f"let k{q} = loan_read(d{R[3]}) {{ |s| let r = ref_from_ptr(read, p{R[1]}, s); {'read(r)' if R[2]=='u8' else 'read(r@p)'} }};"
        if k=='write':
            R=s[1]; return f"loan_read(d{R[3]}) {{ |s| let r = ref_from_ptr(write, p{R[1]}, s); store(r, {T[R[2]][1].format(v=s[2])}) }}; let k{q} = loan_read(d{R[3]}) {{ |s| let r = ref_from_ptr(read, p{R[1]}, s); {'read(r)' if R[2]=='u8' else 'read(r@p)'} }}; assert(k{q} == u8({s[2]}));"
        if k=='grant':
            _,R,own,v,no,yes=s; i=R[1]
            y=f"let OneBacking {{ allocation, raw }} = g{i}; let a{i} = allocation; "
            if R[0]=='raw': y+=f"let r{i} = raw; "
            else: y+=f"let s{i} = into_slot<{R[2]}>(raw); "+''.join(f"let d{d[1]} = lifetime_domain(); " for d in own)+f"let p{i} = loan_read(d{R[3]}) {{ |s| initialize(s{i}, {T[R[2]][1].format(v=v)}, s) }}; "
            return f"match try_allocate_one<{R[2]}>() {{ None => {{ {B(no)} unit }}, Some(g{i}) => {{ {y}{B(yes)} unit }}, }};"
        if k=='if': return f"if ({s[1]}) {{ {B(s[2])} unit }} else {{ {B(s[3])} unit }};"
        if k=='match': return f"let w{q} = w; match w{q} {{ A => {{ {B(s[1])} unit }}, B(v) => {{ {B(s[2])} unit }}, }};"
        if k=='loop': return f"loop (i = usize(0)) {{ if (i < n) {{ {B(s[1])} continue(i + usize(1)); }} else {{ break unit; }} }};"
        if k=='exit': return f"if ({s[1]}) {{ {B(s[3])} "+{'return':'return u8(9);','break':'break unit;','continue':'continue(i + usize(1));'}[s[2]]+" } else { unit };"
    B=lambda b:' '.join(map(one,b))
    return "struct Node { p: u8, q: usize }\nsum Way { A, B(u8) }\nfn f(n: usize, x: u8, w: Way) -> u8 { "+B(b)+" u8(1) }\n"
ARGS=[(n,x,w) for n in(0,1,3) for x in(0,5) for w in(0,1)]
def full(b,seed): return text(b,seed)+"fn main() -> unit { "+' '.join(f"let o{j} = f(usize({n}), u8({x}), {'Way::B(u8(1))' if w else 'Way::A'});" for j,(n,x,w) in enumerate(ARGS))+" unit }\n"
WR='''#include <stdlib.h>
#include <stdio.h>
void *__real_malloc(size_t);void __real_free(void*);static long n;static struct{void*p;long q;}t[4096];
void *__wrap_malloc(size_t s){char*k=getenv("FAILN"),*m=getenv("FAILM");n++;if(k&&(m?n>=atol(k):n==atol(k))){printf("N%ld ",n);return 0;}void*r=__real_malloc(s);for(int i=0;;i++)if(!t[i].p){t[i].p=r;t[i].q=n;break;}printf("A%ld ",n);return r;}
void __wrap_free(void*q){if(!q)return;for(int i=0;i<4096;i++)if(t[i].p==q){t[i].p=0;printf("F%ld ",t[i].q);__real_free(q);return;}printf("BAD ");}
'''
def sim(b,fails):
    st={'tr':[],'q':0}
    for a in ARGS: run(b,*a,fails,st)
    return st
def mutate(b,r):
    """break one responsibility"""
    import copy
    b=copy.deepcopy(b); sites=[]
    def walk(l):
        for i,s in enumerate(l):
            if s[0]=='free': sites.append((l,i))
            for x in s:
                if isinstance(x,list): walk(x)
    walk(b)
    if not sites: return None
    l,i=r.choice(sites); x=l[i][1]; k=r.choice(['drop','dup','swap','use','dom'])
    if k=='drop': del l[i]
    elif k=='dup': l.insert(i+1,l[i])
    elif k=='swap':
        if i+1>=len(l): return None
        l[i],l[i+1]=l[i+1],l[i]
    elif k=='use':
        if x[0]!='node': return None
        l.insert(i+1,('read',x))
    else:
        if x[0]!='node': return None
        l.insert(i,('free',('dom',x[3])))
    return k,b
def job(seed):
    b=gen(seed); f=f"{D}/{seed}"; r=random.Random(seed); out=[]; m='ok'
    if NEG:
        z=mutate(b,r)
        if not z: return [('skip',)]
        m,b=z
    bad=None
    try: sim(b,lambda q:False)
    except Bad as e: bad=str(e)
    if NEG and not bad:
        for k in range(1,30):
            for later in(0,1):
                try: sim(b,(lambda q:q>=k) if later else (lambda q:q==k))
                except Bad as e: bad=str(e)
    if not NEG and bad: return [('GENERATOR',seed,bad)]
    src=full(b,seed); open(f+'.nl','w').write(src)
    k=subprocess.run([BIN,f+'.nl'],capture_output=True,timeout=100); n=allocs(b)
    if k.returncode:
        c=subprocess.run([BIN,'--check',f+'.nl'],capture_output=True).returncode; code=k.stderr.decode().split('[')[-1].split(']')[0]
        if c==0: return [('C17',seed,code)]
        return [('neg-rejected',m,code)] if bad else [('REJECT',code,seed,n)]
    if bad: return [('UNSOUND',seed,m,bad)]
    open(f+'.c','wb').write(k.stdout); o='-O2' if seed%2 else '-O0'
    g=subprocess.run(['gcc-14','-std=c17','-Wall','-Wextra','-Werror','-Wpedantic',o,'-fsanitize=undefined','-Wl,--wrap=malloc,--wrap=free',f+'.c',D+'/wrap.c','-o',f],capture_output=True)
    if g.returncode: return [('CC',seed,g.stderr[:300])]
    try:
        total=sim(b,lambda q:False)['q']; ks=[(0,0)]+[(k,l) for k in sorted(r.sample(range(1,total+1),min(total,7))) for l in(0,1)]; paths=0
        for k,l in ks:
            e=dict(os.environ); e.pop('FAILN',0)
            if k: e['FAILN']=str(k)
            if l: e['FAILM']='1'
            st=sim(b,(lambda q:False) if not k else (lambda q:q>=k) if l else (lambda q:q==k))
            p=subprocess.run([f],env=e,capture_output=True,text=True); want=' '.join(a+str(q) for a,q in st['tr']); paths+=1
            if p.returncode or p.stderr: return [('RC',seed,k,l,p.returncode,p.stderr[:100])]
            if p.stdout.split()!=want.split(): return [('TRACE',seed,k,l,p.stdout[:80],want[:80])]
    finally: os.remove(f)
    return [('native',n,paths,seed)]
if __name__=='__main__':
    BIN,S,N,D=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; NEG=len(sys.argv)>5; os.makedirs(D,exist_ok=True)
    open(D+'/wrap.c','w').write(WR); C=Counter(); P=0; ex={}
    with ThreadPoolExecutor(4) as p:
        for o in p.map(job,range(S,S+N)):
            for x in o:
                if x[0]=='native': C['native',min(x[1],12)]+=1; P+=x[2]
                elif x[0]=='REJECT': C[x[:2]]+=1; ex.setdefault(x[1],[]).append((x[3],x[2]))
                elif x[0] in('neg-rejected','skip'): C[x]+=1
                else: C[x[0]]+=1; print(x,flush=True)
    for k,v in sorted(C.items(),key=str): print(v,k)
    print('paths',P,{k:sorted(v)[:4] for k,v in ex.items()})
