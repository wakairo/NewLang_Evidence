#!/usr/bin/env python3
"""joined.py NEW [OLD...] -- (#2701)
owner  an owner that two arms of an if, a match or a function made again after different stores, then written, read and ended; right, or wrong by one change
known  a sum whose tag is known, with an owner in the tag that is not there: what the arm that comes does (leaves, gives, builds the sum again, goes on round a loop) x what it holds x where it stands
Right ones that are accepted must give C, run under ASan for c = 0, 1 and for each failing allocation, and give the value computed here; wrong ones must be refused."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
H='''struct N { k: u8, next: Option<ptr<N>> }
struct O { r: ptr<N>, a: Allocation, d: LifetimeDomain }
sum Made { Got(O), No }
fn make(v: u8) -> Made { match try_allocate_one<N>() { None => { Made::No }, Some(g) => { let OneBacking { allocation, raw } = g; let m = allocation; let e = into_slot<N>(raw); let d = lifetime_domain(); let p = loan_read(d) { |s| initialize(e, N { k: v, next: Option<ptr<N>>::None }, s) }; Made::Got(O { r: p, a: m, d: d }) }, } }
fn close(o: O) -> unit { let O { r, a, d } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
'''
GO=lambda b:'export(c) fn go(c: bool) -> u8 { match make(u8(1)) { No => { u8(99) }, Got(x) => { match make(u8(2)) { No => { close(x); u8(98) }, Got(y) => { '+b+' }, } }, } }\n'
W=lambda i,s:f'loan_read(d{i}) {{ |t| let w = ref_from_ptr(write, r{i}, t); {s} }}; '
OP=lambda h,i:f'let O {{ r: r{i}, a: a{i}, d: d{i} }} = {h}; '
RE=lambda i:f'O {{ r: r{i}, a: a{i}, d: d{i} }}'
GETK=lambda i:f'loan_read(d{i}) {{ |t| let w = ref_from_ptr(read, r{i}, t); read(w@k) }}'
ACT={'as it is':('',None),'made again':(None,None),'link':('store(w@next, Option<ptr<N>>::Some(q))',None),'no link':('store(w@next, Option<ptr<N>>::None)',None),'number':('store(w@k, u8(5))',5),'link and number':('store(w@next, Option<ptr<N>>::Some(q)); store(w@k, u8(4))',4)}
def arm(n):
    s,_=ACT[n]
    return 'x' if s=='' else OP('x',1)+(W(1,s) if s else '')+RE(1)
def owner():
    for (p,q),form,link,after in itertools.product(itertools.product(ACT,ACT),('if','match','function','all in a function'),('other','its own'),('nothing','write number','write link','read')):
        for bad in(None,'forget','twice','old ptr','table'):
            if bad and (len(p)+len(q)+len(after))%2 and p!=q: continue   # thin the wrong ones out
            A,B=arm(p),arm(q); j=f'if (c) {{ {A} }} else {{ {B} }}' if form!='match' else f'match o {{ Some(z_) => {{ {A} }}, None => {{ {B} }}, }}'; f=''
            g='let O { r: r9, a: a9, d: d9 } = '+('y' if link=='other' else 'x')+'; let q = r9; let '+('y9' if link=='other' else 'x')+' = O { r: r9, a: a9, d: d9 }; '
            j0=j
            if form=='function': f='fn join(x: O, q: ptr<N>, c: bool) -> O { '+j+' }\n'; j='join(x, q, c)'
            b=g+('let o = if (c) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; ' if form=='match' else '')+f'let x1 = {j}; '; v=[ACT[q][1] or 1,ACT[p][1] or 1]
            keep=b; b=('' if form=='all in a function' else b)+OP('x1',2)
            if after=='write number': b+=W(2,'store(w@k, u8(3))'); v=[3,3]
            if after=='write link': b+=W(2,'store(w@next, Option<ptr<N>>::None)')
            if form=='all in a function': f=f'fn all(x: O, q: ptr<N>, c: bool) -> O {{ let x1 = {j0}; {b}{RE(2)} }}\n'; b=keep.replace(f'let x1 = {j0}','let x1 = all(x, q, c)')+OP('x1',2)
            b+=f'let k = {GETK(2)}; ' if after!='nothing' or bad=='table' else 'let k = u8(0); '
            if after=='nothing': v=[0,0]
            if bad=='table': n=max(ACT[q][1] or 1,ACT[p][1] or 1) if after!='write number' else 3; b+=f'let t_ = Array<u8,{n}>{{{", ".join(["u8(7)"]*n)}}}; let k_ = loan_read(t_) {{ |s| read(element(array_span(s), usize(k))) }}; '
            b+=f'let x3 = {RE(2)}; '+('' if bad=='forget' else 'close(x3); ')+('close(x3); ' if bad=='twice' else '')
            if bad=='old ptr': b+='let k_ = loan_read(d2) { |t| let w = ref_from_ptr(read, r2, t); read(w@k) }; '
            yield ('owner',f'{p} / {q}',form,link,after,bad or 'right'),H+f+GO(b+('close(y9); ' if link=='other' else 'close(y); ')+('k_' if bad in('table','old ptr') else 'k')),None if bad else v
# what the tag holds: type, text of a value, text that gives a u8 from v, the u8
S0='struct Q { p: u8, m: bool }\nstruct Q2 { q: Q, n: usize }\nsum E { X, Y(u8) }\n'
HOLD={'u8':('u8','u8(3)','v',3),'bool':('bool','c','{ if (v) { u8(1) } else { u8(0) } }','c'),'usize':('usize','usize(7)','u8(v)',7),'product':('Q','Q { p: u8(3), m: c }','v@p',3),'nested':('Q2','Q2 { q: Q { p: u8(6), m: true }, n: usize(2) }','{ let Q2 { q, n } = v; let Q { p, m } = q; p + u8(n) }',8),
'Option':('Option<u8>','Option<u8>::Some(u8(9))','{ match v { Some(w) => { w }, None => { u8(0) }, } }',9),'sum':('E','E::Y(u8(8))','{ match v { X => { u8(0) }, Y(w) => { w }, } }',8),'pointer':('ptr<N>','r9','loan_read(d9) { |t| let w = ref_from_ptr(read, v, t); read(w@k) }',2)}
def known():
    for (h,(T,mk,use,val)),tags,act,pos in itertools.product(HOLD.items(),('one owner','two owners','an empty tag too'),('leaves','gives','builds again','builds again twice','half leaves','round a loop','hands to a function'),('let','tail','statement','argument')):
        X='sum G { A(O), '+{'one owner':'','two owners':'B(O), ','an empty tag too':'Z, '}[tags]+f'C({T}), }}\n'; no=lambda e:{'one owner':'','two owners':f'B(o) => {{ close(o); {e} }}, ','an empty tag too':f'Z => {{ {e} }}, '}[tags]
        end=lambda g,body,e='u8(1)':f'match {g} {{ A(o) => {{ close(o); {e} }}, {no(e)}C(v) => {{ {body} }}, }}'
        again=lambda g:f"match {g} {{ A(o) => {{ G::A(o) }}, {dict([('one owner',''),('two owners','B(o) => { G::B(o) }, '),('an empty tag too','Z => { G::Z }, ')])[tags]}C(v) => {{ G::C(v) }}, }}"
        pre=(OP('y',9) if h=='pointer' else '')+'close(x); '; post=('let y9 = '+RE(9)+'; ' if h=='pointer' else '')+('close(y9); ' if h=='pointer' else 'close(y); '); f=''
        b=pre+f'let g = G::C({mk}); '; w=val
        if act=='leaves': e=end('g',f'let u = {use}; {post}return u;')
        elif act=='gives': e=end('g',use)
        elif act=='builds again': b+=f'let g1 = {again("g")}; '; e=end('g1',use)
        elif act=='builds again twice': b+=f'let g1 = {again("g")}; let g2 = {again("g1")}; '; e=end('g2',use)
        elif act=='half leaves': e=end('g',f'if (c) {{ let u = {use}; {post}return u; }} else {{ unit }}; {use}')
        elif act=='round a loop':
            b+='let n_ = loop (i = u8(0), m = u8(0)) { if (i < u8(2)) { let g3 = G::C('+mk+'); let m2 = '+end('g3',use)+'; continue(i + u8(1), m2); } else { break m; } }; '; e='{ '+end('g','n_')+' }'
        else:
            f=f'fn taking(g: G, c: bool) -> u8 {{ {end("g",use if h!="pointer" else "u8(2)")} }}\n'; e='taking(g, c)'
        if pos=='let': b+=f'let z = {e}; {post}z'
        elif pos=='tail': b+=('{ let z = '+e+'; '+post+'z }')
        elif pos=='statement':
            if act!='leaves': continue
            b+=e.replace('close(o); u8(1)','close(o); unit').replace('{ u8(1) }','{ unit }')+f'; {post}u8(1)'
        else: b+=f'let z = add(u8(0), {e}); {post}z'
        yield ('known',h,tags,act,pos,'right'),H+S0+X+'fn add(a: u8, b: u8) -> u8 { a / u8(2) + b / u8(2) }\n'+f+GO(b),[(lambda u:u if act=='leaves' or pos!='argument' or act=='half leaves' and c else u//2)(c if w=='c' else w) for c in(0,1)]
MAIN='''#include <stdio.h>
#include <stdlib.h>
#include "l.h"
static int at,k; void *__real_malloc(size_t); void *__wrap_malloc(size_t s){return ++k==at?0:__real_malloc(s);} void *__real_calloc(size_t,size_t); void *__wrap_calloc(size_t a,size_t b){return ++k==at?0:__real_calloc(a,b);}
int main(void){for(at=0;at<3;at++)for(int c=0;c<2;c++){k=0;printf("%d ",go(c));}return 0;}
'''
def sh(*c,d=None): return subprocess.run(list(map(str,c)),cwd=d,capture_output=True,text=True,timeout=120)
def one(x):
    name,t,v=x; A=[]; run=''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t)
        for c in C:
            q=sh(c,'--check','a.nl',d=d); A.append('accepted' if q.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,'?'+q.stderr[:80]])[1])
            if q.returncode==0:
                q=sh(c,'--emit-c-library','l','a.nl',d=d)
                if q.returncode: A[-1]='no C'
                elif c==C[0] and v:
                    open(d+'/m.c','w').write(MAIN); q=sh('sh','-c','gcc -std=gnu17 -O1 -g -w -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=calloc m.c l*.c -o m && ./m',d=d); g=q.stdout.split()
                    run='ran' if q.returncode==0 and g[2:]==['99','99','98','98'] and all(w is None or str(w)==y for w,y in zip(v,g)) else f'DIFFERS {v} {g} {q.stderr[:150]}'
    return name,A,v is not None,run,t
if __name__=='__main__':
    C=[os.path.abspath(c) for c in sys.argv[1:]]; X=list(ThreadPoolExecutor(4).map(one,[*owner(),*known()])); print('programs',len(X))
    for kind in('owner','known'):
        Y=[x for x in X if x[0][0]==kind]
        for i,c in enumerate(C):
            print(kind,os.path.basename(c),'right',dict(collections.Counter(x[1][i] for x in Y if x[2])),'| wrong',dict(collections.Counter(x[1][i] for x in Y if not x[2])))
        print('  run',dict(collections.Counter(x[3] for x in Y if x[3]).most_common(6)))
        for i in range(1,len(C)):
            for l,a,b in(('LOST',1,0),('gained',0,1)):
                Z=[x for x in Y if (x[1][i]=='accepted')==a and (x[1][0]=='accepted')==b]; print(f'  {l} against {os.path.basename(C[i])}: right',sum(x[2] for x in Z),'wrong',sum(not x[2] for x in Z))
        for code in {x[1][0] for x in Y if x[2]}-{'accepted'}:
            Z=[x for x in Y if x[2] and x[1][0]==code]; print('  right, refused',code,len(Z),[collections.Counter(x[0][j] for x in Z).most_common(3) for j in range(1,len(Z[0][0])-1)])
            if '/tmp' in os.environ.get('SHOW',''): open(f'{os.environ["SHOW"]}/{kind}-{code.strip("?")[:30].replace("/","_").replace(" ","_")}.nl','w').write(min(Z,key=lambda x:len(x[4]))[4])
