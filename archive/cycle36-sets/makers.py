#!/usr/bin/env python3
"""makers.py NEWLANGC... [--loops] [--random SEED COUNT] [--run N] [--keep] -- functions that make, renew, end, keep and choose owners, with an early way out, judged against the truth and never against an older compiler (words B to D of #2596, order 4 of cycle 36).
One to three random functions take one or two owners (or none) and give back an owner, a sum that may hold one, an owner beside a number, or a number. The entry calls them in a row, writes, links, and keeps the ptrs that it had before. At the end some ptr, old or new, straight or through a link, is read under some Domain, and the number is an index.
The truth: a model of the heap runs the program for c = 0..4 and for each allocation that may fail; wrong means that some run reads through a ptr whose root has ended or is of another Domain, or reads outside the table, or leaves an owner behind."""
import collections,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
a=sys.argv[1:]; seed,count,nrun,keep=1,3000,150,False
if '--random' in a: i=a.index('--random'); seed,count=int(a[i+1]),int(a[i+2]); del a[i:i+3]
if '--run' in a: i=a.index('--run'); nrun=int(a[i+1]); del a[i:i+2]
if '--keep' in a: a.remove('--keep'); keep=True
LOOPS='--loops' in a; a=[x for x in a if x!='--loops']
CS=a; N=lambda k:f'usize({k})'; L='Option<ptr<Node>>'
H=f'struct Node {{ a: usize, next: {L} }}\nstruct Hold {{ at: ptr<Node>, mem: Allocation, life: LifetimeDomain }}\nstruct With {{ at: ptr<Node>, mem: Allocation, life: LifetimeDomain, n: usize }}\nsum Maybe {{ No, Got(Hold) }}\n'
H+=f'fn make(v: usize) -> Maybe {{ match try_allocate_one<Node>() {{ None => {{ Maybe::No }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; let m = allocation; let e = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) {{ |s| initialize(e, Node {{ a: v, next: {L}::None }}, s) }}; Maybe::Got(Hold {{ at: p, mem: m, life: d }}) }}, }} }}\n'
shut=lambda t:t.replace('~','')+' }, }'*t.count('~')
class Ret(Exception): pass
class Bad(Exception): pass
class Heap:
    def __init__(s,fail): s.n=[]; s.left=fail; s.d=0
    def root(s,v,d): s.n.append(dict(a=v,next=None,d=d,live=True)); return len(s.n)-1
    def dom(s): s.d+=1; return s.d
    def at(s,p,d):
        q=s.n[p]
        if not q['live'] or q['d']!=d: raise Bad('root')
        return q
class G:
    def __init__(s,sd): s.r=random.Random(sd); s.k=300; s.fns=[]
    def nm(s): s.k+=1; return s.k
    # a path: text and steps; env: names -> values; owned: the numbers of the triples p/m/l held here
    def open_(s,h):
        i=s.nm()
        def f(e,H): e[f'p{i}'],e[f'l{i}']=e[h]
        return i,f'let Hold {{ at: p{i}, mem: m{i}, life: l{i} }} = {h}; ',f
    hold=staticmethod(lambda i:f'Hold {{ at: p{i}, mem: m{i}, life: l{i} }}')
    def end(s,i):
        def f(e,H): H.at(e[f'p{i}'],e[f'l{i}'])['live']=False
        n=s.nm(); return f'let e{n} = loan_exclusive_read(l{i}) {{ |k| destroy(p{i}, k) }}; finalize_domain(l{i}); deallocate(m{i}, erase_slot<Node>(e{n})); ',f
    def put(s,i,v):
        def f(e,H): H.at(e[f'p{i}'],e[f'l{i}'])['a']=v
        return f'loan_read(l{i}) {{ |s| let w = ref_from_ptr(write, p{i}, s); store(w@a, {N(v)}) }}; ',f
    def renew(s,i,v,new):
        j=s.nm(); t=f'let e{j} = loan_exclusive_read(l{i}) {{ |k| destroy(p{i}, k) }}; '+(f'finalize_domain(l{i}); let l{j} = lifetime_domain(); ' if new else f'let l{j} = l{i}; ')+f'let p{j} = loan_read(l{j}) {{ |s| initialize(e{j}, Node {{ a: {N(v)}, next: {L}::None }}, s) }}; let m{j} = m{i}; '
        def f(e,H): H.at(e[f'p{i}'],e[f'l{i}'])['live']=False; d=H.dom() if new else e[f'l{i}']; e[f'l{j}']=d; e[f'p{j}']=H.root(v,d)
        return j,t,f
    def cond(s):
        m=s.r.randint(0,3); o=s.r.choice(['==','==','<']); return f'c {o} u8({m})',(lambda e:e['c']==m) if o=='==' else (lambda e:e['c']<m)
    def steps(s,own,ty,ret):
        """some steps, changing the list of what is owned"""
        T='';F=[]
        for _ in range(s.r.choice([0,1,1,2])):
            k=s.r.choice(['put','renew','renew new','made'])
            if k=='put' and own: t,f=s.put(s.r.choice(own),s.r.randint(0,6))
            elif k.startswith('renew') and own: x=s.r.randrange(len(own)); own[x],t,f=s.renew(own[x],s.r.randint(0,6),k!='renew')
            elif k=='made' and len(own)<3: t,f=s.made(own,ty,ret)
            else: continue
            T+=t;F.append(f)
        return T,F
    def made(s,own,ty,ret=False):
        h=f'h{s.nm()}'; v=s.r.randint(0,6); t0,F0=s.leave(list(own),ty,ret,False); i,t1,f1=s.open_(h); own.append(i)
        def f(e,H):
            if H.left==0: H.left=-1; run(F0,dict(e),H)
            if H.left>0: H.left-=1
            d=H.dom(); e[h]=(H.root(v,d),d); f1(e,H)
        return f'match make({N(v)}) {{ No => {{ {t0} }}, Got({h}) => {{ ~{t1}',f        # all that follows stands in the arm
    def leave(s,own,ty,ret,ok=True):
        """ends what is not handed back and gives the result of type ty"""
        own=list(own); T='';F=[]; give=None
        if ty in('Hold','With'): give=own.pop(s.r.randrange(len(own)))          # always has one: see below
        elif ty=='Maybe' and own and s.r.random()<(.75 if ok else .4): give=own.pop(s.r.randrange(len(own)))
        num=s.r.randint(0,6); src=None
        if ty in('With','usize') and (own or give is not None) and s.r.random()<.6:
            j=s.r.choice(own+([give] if give is not None else [])); x=f'n{s.nm()}'; T+=f'let {x} = loan_read(l{j}) {{ |s| let r = ref_from_ptr(read, p{j}, s); read(r@a) }}; '; src=x
            def g(e,H): e[x]=H.at(e[f'p{j}'],e[f'l{j}'])['a']
            F.append(g)
        s.r.shuffle(own)
        for i in own: t,f=s.end(i); T+=t;F.append(f)
        n=src or N(num); val=lambda e:e[src] if src else num
        y={'Hold':lambda:s.hold(give),'With':lambda:f'With {{ at: p{give}, mem: m{give}, life: l{give}, n: {n} }}','Maybe':lambda:f'Maybe::Got({s.hold(give)})' if give is not None else 'Maybe::No','usize':lambda:n}[ty]()
        def g(e,H): raise Ret((None if give is None else (e[f'p{give}'],e[f'l{give}']),val(e)))
        F.append(g); return T+(f'return {y}; ' if ret else y),F
    def fn(s):
        r=s.r; np=r.choice([0,1,1,1,2,2]); ty=r.choice(['Hold','With','Maybe','Maybe','usize']) if np else 'Maybe'; i0=s.nm(); own=[];T='';F=[]; ps=[f'h{s.nm()}' for _ in range(np)]
        for h in ps: i,t,f=s.open_(h); own.append(i); T+=t;F.append(f)
        t,f=s.steps(own,ty,False); T+=t;F+=f
        for _ in range(r.choice([0,1,1,2])):
            c,cf=s.cond(); o=list(own); t1,f1=s.steps(o,ty,True) if r.random()<.5 else ('',[]); t2,f2=s.leave(o,ty,True); B=f1+f2
            T+=f'if ({c}) {{ {shut(t1+t2)}}} else {{ unit }}; '; F.append(lambda e,H,cf=cf,B=B:run(B,dict(e),H) if cf(e) else None)
            if r.random()<.5: t,f=s.steps(own,ty,False); T+=t;F+=f
        t,f=s.leave(own,ty,False); T+=t;F+=f
        q=dict(name=f'fun{i0}',n=np,ty=ty,ps=ps,text=f'fn fun{i0}({"".join(h+": Hold, " for h in ps)}c: u8) -> {ty} {{ {shut(T)} }}\n',run=F); s.fns.append(q)
    def call(s,own,ptrs):
        f=s.r.choice([q for q in s.fns if q['n']<=len(own)] or [None])
        if not f: return '',lambda e,H:None
        A=s.r.sample(own,f['n']); [own.remove(i) for i in A]; x=f'x{s.nm()}'; t=f'{f["name"]}({"".join(s.hold(i)+", " for i in A)}c)'; post=lambda e,H,r:None
        def go(e,H):
            try: run(f['run'],{'c':e['c'],**{h:(e[f'p{i}'],e[f'l{i}']) for h,i in zip(f['ps'],A)}},H)
            except Ret as q: return q.args[0]
        if f['ty']=='usize':
            def g(e,H): e[x]=go(e,H)[1]
            s.nums.append(x); return f'let {x} = {t}; ',g
        h=f'h{s.nm()}'; 
        if f['ty']=='Hold' and f['n']==1 and s.loops and s.r.random()<.6:       # the function is called in a loop that carries the owner
            K=s.r.choice([0,1,2,3]); y=f'y{s.nm()}'; T=f'let {h} = loop ({y} = u8(0), b{y} = {s.hold(A[0])}) {{ if ({y} < {"u8(%d)"%K if s.r.random()<.5 else "c"}) {{ '; C=' < c)' in T; z=s.r.random()<.5
            T+=(f'let c{y} = {f["name"]}(b{y}, c); continue({y} + u8(1), c{y}); ' if z else f'continue({y} + u8(1), {f["name"]}(b{y}, {y})); ')+f'}} else {{ break b{y}; }} }}; '
            def g(e,H):
                w=(e[f'p{A[0]}'],e[f'l{A[0]}'])
                for r in range(e['c'] if C else K):
                    try: run(f['run'],{'c':e['c'] if z else r,f['ps'][0]:w},H)
                    except Ret as q: w=q.args[0][0]
                e[h]=w
        elif f['ty']=='Hold': T=f'let {h} = {t}; '; g=lambda e,H:e.__setitem__(h,go(e,H)[0])
        elif f['ty']=='With':
            T=f'let With {{ at: p{h}, mem: m{h}, life: l{h}, n: {x} }} = {t}; let {h} = Hold {{ at: p{h}, mem: m{h}, life: l{h} }}; '; s.nums.append(x)
            def g(e,H): e[h],e[x]=go(e,H)
        else:
            E=[s.end(i) for i in own]; T=f'match {t} {{ No => {{ {"".join(q[0] for q in E)}usize(50) }}, Got({h}) => {{ ~'
            def g(e,H):
                r=go(e,H)[0]
                if r is None: [q[1](e,H) for q in E]; raise Ret((None,50))
                e[h]=r
        i,t2,f2=s.open_(h); own.append(i); ptrs.append(i)
        return T+t2,lambda e,H:(g(e,H),f2(e,H))
def run(F,e,H):
    for f in F: f(e,H)
def make(sd):
    g=G(sd); g.loops=LOOPS; r=g.r; [g.fn() for _ in range(r.choice([1,1,2,3]))]; g.nums=[]; own=[];ptrs=[];T='';F=[]
    for v in r.sample([2,3,5],r.choice([1,2,2])):
        t,f=g.made(own,'usize'); T+=t;F.append(f); ptrs.append(own[-1])
    linked=[]
    for _ in range(r.choice([1,1,2,3])):
        if own and r.random()<.35: t,f=g.put(r.choice(own),r.randint(0,6)); T+=t;F.append(f)
        if len(own)>1 and r.random()<.35:
            i,j=r.sample(own,2); linked.append(i); T+=f'loan_read(l{i}) {{ |s| let w = ref_from_ptr(write, p{i}, s); store(w@next, {L}::Some(p{j})) }}; '
            def f(e,H,i=i,j=j): H.at(e[f'p{i}'],e[f'l{i}'])['next']=e[f'p{j}']
            F.append(f)
        t,f=g.call(own,ptrs); T+=t;F.append(f)
    lim=r.choice([4,6,7,7,7,7]); forgot=r.random()<.04; k=r.random(); V=None
    if own and k<.8:
        d=r.choice(own)
        if k<.25 and linked or k<.1:                                        # through a link, under the Domain of d
            i=r.choice(own); T+=f'let o_ = loan_read(l{i}) {{ |s| let r = ref_from_ptr(read, p{i}, s); read(r@next) }}; let v_ = loan_read(l{d}) {{ |s| match o_ {{ None => {{ usize(0) }}, Some(t_) => {{ let r = ref_from_ptr(read, t_, s); read(r@a) }}, }} }}; '
            def V(e,H): q=H.at(e[f'p{i}'],e[f'l{i}'])['next']; return 0 if q is None else H.at(q,e[f'l{d}'])['a']
        else:
            p=r.choice(ptrs) if r.random()<.45 else d; T+=f'let v_ = loan_read(l{d}) {{ |s| let r = ref_from_ptr(read, p{p}, s); read(r@a) }}; '; V=lambda e,H:H.at(e[f'p{p}'],e[f'l{d}'])['a']
    elif g.nums: x=r.choice(g.nums); T+=f'let v_ = {x}; '; V=lambda e,H:e[x]
    else: T+='let v_ = usize(0); '; V=lambda e,H:0
    T+=f'let t_ = Array<u8,{lim}>{{{", ".join("u8(%d)"%(10+i) for i in range(lim))}}}; let z_ = loan_read(t_) {{ |q_| read(element(array_span(q_), v_)) }}; '
    drop=own[:-1] if forgot and own else own
    E=[g.end(i) for i in drop]; T+=''.join(q[0] for q in E)+'usize(z_)'
    out=[];bad=set()
    for fail in range(-1,7):
        for c in range(5):
            Hp=Heap(fail); e={'c':c}
            try:
                run(F,e,Hp); v=V(e,Hp)
                if v>=lim: raise Bad('table')
                [q[1](e,Hp) for q in E]
                if any(n['live'] for n in Hp.n): raise Bad('left')
                out.append(10+v)
            except Ret as q: out.append(q.args[0][1])
            except Bad as q: bad.add(q.args[0])
    return H+''.join(q['text'] for q in g.fns)+f'export(c) fn go(c: u8) -> usize {{ {shut(T)} }}\n',bad,out,'+'.join(sorted(q['ty'] for q in g.fns))
if __name__=='__main__':
    P=[make(seed+i) for i in range(count)]; W=tempfile.mkdtemp(prefix='makers-')
    for i,p in enumerate(P): open(f'{W}/{i}.nl','w').write(p[0])
    def ck(j):
        q=subprocess.run([j[0],'--check',f'{W}/{j[1]}.nl'],capture_output=True,text=True); return 'accepted' if not q.returncode else (re.findall(r'\[([A-Z0-9-]+)',q.stderr) or [str(q.returncode)])[0]
    def one(i):
        d=f'{W}/r{i}'; os.mkdir(d); q=subprocess.run([CS[0],'--emit-c-library','q',f'{W}/{i}.nl'],cwd=d,capture_output=True,text=True)
        if q.returncode: return 'no C',seed+i
        open(d+'/m.c','w').write('#include <stdlib.h>\n#include <stdio.h>\n#include "q.h"\nextern int left;\nint main(void){for(int f=-1;f<7;f++)for(int c=0;c<5;c++){left=f;printf("%d ",(int)go(c));}}\n')
        open(d+'/a.h','w').write('#include <stdlib.h>\nextern int left; static void*my(size_t n){if(left==0){left=-1;return 0;}if(left>0)left--;return malloc(n);}\n')
        t=open(d+'/q.c').read(); open(d+'/q.c','w').write('#include "a.h"\nint left;\n'+t.replace('= malloc;','= my;'))
        g=subprocess.run('gcc -w -fsanitize=address,undefined m.c q.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
        return ('ran' if not g.returncode and list(map(int,g.stdout.split()))==P[i][2] else 'DIFFERS '+g.stderr[:200]),seed+i
    print('programs',count,'right',sum(not p[1] for p in P),dict(collections.Counter('/'.join(sorted(p[1])) or 'right' for p in P)))
    with ThreadPoolExecutor(3) as E:
        A={}
        for c in CS:
            r=A[c]=list(E.map(ck,[(c,i) for i in range(count)])); n=os.path.basename(c); bad=[seed+i for i,p in enumerate(P) if p[1] and r[i]=='accepted']
            for w,g in((False,'right'),(True,'wrong')): print(n,g,dict(collections.Counter(r[i] for i,p in enumerate(P) if bool(p[1])==w).most_common(9)))
            print(n,'WRONG ACCEPTED',len(bad),dict(collections.Counter('/'.join(P[i-seed][1]) for i in bad)),bad[:8])
            if c!=CS[0]: l=[seed+i for i,p in enumerate(P) if not p[1] and r[i]=='accepted'!=A[CS[0]][i]]; print('  LOST against it',len(l),l[:8],'gained',sum(not p[1] and r[i]!='accepted'==A[CS[0]][i] for i,p in enumerate(P)))
        ok=[i for i,p in enumerate(P) if not p[1] and A[CS[0]][i]=='accepted'][:nrun]; q=list(E.map(one,ok)); print('run',dict(collections.Counter(x[0][:7] for x in q)),[x for x in q if x[0]!='ran'][:4])
    print(W) if keep else subprocess.run(['rm','-rf',W])
