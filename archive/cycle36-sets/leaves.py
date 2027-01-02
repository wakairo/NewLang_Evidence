#!/usr/bin/env python3
"""leaves.py NEW [OLD...] [--keep DIR] -- a function that leaves early on one way sets a link (or not); then the link is followed one to three times and the end is written, in place or by a function (#2596, found at 52c90a07).
Every combination. A model runs each program for c = 0, 1; the caller then adds to the number b of one node what just fits (right) or one more (wrong)."""
import collections,itertools,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
import tempfile
D='d: ref<read,LifetimeDomain>'; ST=lambda w,v:f'{{ let w_ = ref_from_ptr(write, {w}, d); store(w_@next, {v}) }}'
VAL={'p':'Option<ptr<Node>>::Some(hp)','q':'Option<ptr<Node>>::Some(hq)','none':'Option<ptr<Node>>::None'}
FORM={ # text of the body, and the values it stores for c = 0, 1
'arms':lambda a,b:(f'if (c) {{ unit }} else {{ {ST("hq",a)}; unit }}',(1,0)),
'leaves, then stores':lambda a,b:(f'if (c) {{ return unit; }} else {{ unit }}; {ST("hq",a)}; unit',(1,0)),
'leaves, or stores in the arm':lambda a,b:(f'if (c) {{ return unit; }} else {{ {ST("hq",a)} }}; unit',(1,0)),
'stores and leaves':lambda a,b:(f'if (c) {{ {ST("hq",a)}; return unit; }} else {{ unit }}; unit',(0,1)),
'stores another and leaves':lambda a,b:(f'if (c) {{ {ST("hq",b)}; return unit; }} else {{ unit }}; {ST("hq",a)}; unit',(1,2)),
'always':lambda a,b:(f'{ST("hq",a)}; unit',(1,1))}
def caller(links,who,add):
    N=dict(x=(1,4),y=(2,5),z=(3,6)); t='export(c) fn go(c: bool) -> usize { let d = lifetime_domain(); '; E=lambda n:f'let u{n} = loan_exclusive_read(d) {{ |t| destroy({n}, t) }}; deallocate(m{n}, erase_slot<Node>(u{n})); '
    for i,n in enumerate('xyz'): t+=f'let g{n} = match try_allocate_one<Node>() {{ None => {{ {"".join(E(m) for m in "xyz"[:i])}finalize_domain(d); return usize(999); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{n}, raw: w{n} }} = g{n}; let i{n} = into_slot<Node>(w{n}); let {n} = loan_read(d) {{ |s| initialize(i{n}, Node {{ a: usize({N[n][0]}), b: usize({N[n][1]}), next: Option<ptr<Node>>::None }}, s) }}; '
    for n,v in links.items():
        if v: t+=f'loan_read(d) {{ |s| let w = ref_from_ptr(write, {n}, s); store(w@next, Option<ptr<Node>>::Some({v})) }}; '
    return t+f'loan_read(d) {{ |s| f(x, y, c, s) }}; let v0 = loan_read(d) {{ |s| let r = ref_from_ptr(read, {who}, s); read(r@b) }}; let o0 = v0 + usize({add}); let a0 = v0 % usize(100); '+''.join(E(n) for n in 'xyz')+'finalize_domain(d); a0 }\n'
def programs():
    for form,(a,b),ly,lz,lx,deep,how in itertools.product(FORM,(('p','none'),('none','p'),('q','p'),('p','q')),('z','x',None),('x','y',None),(None,'z'),(1,2,3),('here','a function','a function that may leave')):
        if b!='none' and form!='stores another and leaves' and (a,b)==('p','q'): continue
        body,what=FORM[form](VAL[a],VAL[b]); w=lambda t:f'{{ let w_ = ref_from_ptr(write, {t}, d); store(w_@b, usize(70)) }}'
        put={'here':w(f't{deep}')+'; unit','a function':f'put(t{deep}, c, d); unit','a function that may leave':f'put(t{deep}, c, d); unit'}[how]
        H=f'struct Node {{ a: usize, b: usize, next: Option<ptr<Node>> }}\nfn set(hp: ptr<Node>, hq: ptr<Node>, c: bool, {D}) -> unit {{ {body} }}\n'
        if how!='here': H+=f'fn put(t: ptr<Node>, c: bool, {D}) -> unit {{ '+('if (c) { unit } else { return unit; }; ' if 'leave' in how else '')+w('t')+'; unit }\n'
        g=put
        for i in range(deep,0,-1): g=f'let l{i} = {{ let r_ = ref_from_ptr(read, {"q" if i==1 else f"t{i-1}"}, d); read(r_@next) }}; match l{i} {{ None => {{ unit }}, Some(t{i}) => {{ {g} }}, }}'
        H+=f'fn f(p: ptr<Node>, q: ptr<Node>, c: bool, {D}) -> unit {{ set(p, q, c, d); {g} }}\n'; R=[]
        for c in(0,1):
            L=dict(y=ly,z=lz,x=lx); B=dict(x=4,y=5,z=6); k=what[c]
            if k: L['y']={'p':'x','q':'y','none':None}[a if k==1 else b]
            n='y'
            for _ in range(deep): n=n and L[n]
            if n and (c or 'leave' not in how): B[n]=70
            R.append(B)
        for who in 'xyz':
            top=max(B[who] for B in R)
            for bad in(0,1): yield (form,a+('/'+b if 'another' in form else ''),f'y-{ly} z-{lz} x-{lx}',deep,how,who,'wrong' if bad else 'right'),H+caller(dict(y=ly,z=lz,x=lx),who,2**64-1-top+bad),None if bad else [B[who] for B in R]
def one(x):
    n,t,v=x
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); A=[]
        for c in C: q=subprocess.run([c,'--check',d+'/a.nl'],capture_output=True,text=True); A.append('accepted' if q.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,'?'])[1])
        run=''
        if v and A[0]=='accepted' and (hash(t)%RUN==0 or len(C)>1 and A[1]!='accepted'):
            q=subprocess.run([C[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True); open(d+'/m.c','w').write('#include <stdio.h>\n#include "l.h"\nint main(void){printf("%zu %zu",go(0),go(1));return 0;}\n')
            q=subprocess.run('gcc -std=gnu17 -O1 -w -fsanitize=address,undefined m.c l*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); run='ran' if q.stdout==f'{v[0]} {v[1]}' and not q.returncode else 'DIFFERS '+q.stdout+q.stderr[:80]
    return n,A,v is not None,run,t
if __name__=='__main__':
    keep=None; A=sys.argv[1:]
    if '--keep' in A: i=A.index('--keep'); keep=A[i+1]; del A[i:i+2]; os.makedirs(keep,exist_ok=True)
    C=list(map(os.path.abspath,A)); RUN=int(os.environ.get('RUN','20')); X=list(ThreadPoolExecutor(4).map(one,list(programs())[::int(os.environ.get('EVERY','1'))])); print('programs',len(X),'right',sum(x[2] for x in X))
    for i,c in enumerate(C):
        W=[x for x in X if not x[2] and x[1][i]=='accepted']; print(os.path.basename(c),'right',dict(collections.Counter(x[1][i] for x in X if x[2])),'| WRONG ACCEPTED',len(W),[dict(collections.Counter(x[0][j] for x in W)) for j in range(6)] if W else '')
        if keep and W: open(f'{keep}/{os.path.basename(c)}.nl','w').write(min(W,key=lambda x:len(x[4]))[4])
        if i: Z=[x for x in X if x[2] and x[1][i]=='accepted'!=x[1][0]]; print('  LOST against it',len(Z),[x[0] for x in Z[:2]],'gained',sum(x[2] and x[1][0]=='accepted'!=x[1][i] for x in X))
    print('run',dict(collections.Counter(x[3] for x in X if x[3]).most_common(5)))
