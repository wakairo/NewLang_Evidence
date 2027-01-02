#!/usr/bin/env python3
"""lentref.py NEW [OLD...] [--keep DIR] -- a `ptr` that was chosen is borrowed, and the `ref` is used here or handed to a function: check, C and the value, in both arms (#2701, cycle 36).
Place of the two nodes x how the ptr is chosen x what is done with the ref x where the value goes. x has k = 3, y has k = 5; a write puts 7. The model is the choice. A right program must be accepted, give C and the value; a wrong one (a table for 3 only) must be refused."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
H='''struct N { k: u8, t: u8 }
fn rd(r: ref<read,N>) -> u8 { read(r@k) }
fn rk(r: ref<read,u8>) -> u8 { read(r) }
fn through(r: ref<read,N>) -> u8 { rd(r) }
fn with(a: u8, r: ref<read,N>) -> u8 { let v = read(r@k); if (v < u8(200)) { if (a < u8(9)) { v + a } else { u8(0) } } else { u8(0) } }
fn two(r: ref<read,N>, s: ref<read,N>) -> u8 { read(r@k) / u8(2) + read(s@k) / u8(2) + u8(1) }
fn maybe(r: ref<read,N>) -> Option<u8> { Option<u8>::Some(read(r@k)) }
fn wr(r: ref<write,N>) -> unit { store(r@k, u8(7)) }
fn wk(r: ref<write,u8>) -> unit { store(r, u8(7)) }
fn wback(r: ref<write,N>) -> u8 { let v = read(r@k); store(r@k, u8(7)); v }
sum Way { A(ptr<N>), B(ptr<N>), }
'''
OPT='let o = if (c) { Option<u8>::Some(u8(1)) } else { Option<u8>::None }; '
HOW={'one (control)':'let p = px; ','if':'let p = if (c) { px } else { py }; ','match':OPT+'let p = match o { Some(z_) => { px }, None => { py }, }; ','twice':'let p0 = if (c) { py } else { px }; let p = if (c) { px } else { if (c) { p0 } else { py } }; ',
'a sum':'let w_ = if (c) { Way::A(px) } else { Way::B(py) }; let p = match w_ { A(q) => { q }, B(q) => { q }, }; ','an option':'let w_ = if (c) { Option<ptr<N>>::Some(px) } else { Option<ptr<N>>::None }; let p = match w_ { Some(q) => { q }, None => { py }, }; ',
'loop':'let n_ = if (c) { u8(1) } else { u8(0) }; let p = loop (i = u8(0), z = py) { if (i < n_) { continue(i + u8(1), px); } else { break z; } }; ','a function':'let p = pick(px, py, c); ','in the loan':None}
PICK='fn pick(a: ptr<N>, b: ptr<N>, c: bool) -> ptr<N> { if (c) { a } else { b } }\n'
# name: (text over r, the value from k, writes)
USE={'here':('read(r@k)',lambda k:k,0),'a function':('rd(r)',lambda k:k,0),'a function, the field':('rk(r@k)',lambda k:k,0),'two functions deep':('through(r)',lambda k:k,0),'a function, with a number':('with(u8(1), r)',lambda k:k+1,0),'a function, twice the ref':('two(r, r)',lambda k:k//2*2+1,0),
'a function, the other field':('rk(r@t)',lambda k:k+1,0),'a function that gives an Option':('{ let m_ = maybe(r); match m_ { Some(v) => { v }, None => { u8(0) }, } }',lambda k:k,0),'here and a function':('{ let a_ = read(r@k); a_ / u8(2) + rd(r) / u8(2) }',lambda k:k//2*2,0),'in one arm only':('{ if (c) { rd(r) } else { read(r@k) } }',lambda k:k,0),
'writes here':('{ store(r@k, u8(7)); u8(1) }',lambda k:1,1),'a function writes':('{ wr(r); u8(1) }',lambda k:1,1),'a function writes the field':('{ wk(r@k); u8(1) }',lambda k:1,1),'a function writes and gives the old':('wback(r)',lambda k:k,1)}
GOES={'let':lambda e:f'let v = {e}; ','argument':lambda e:f'let v = id({e}); ','condition':lambda e:f'let v = if ({e} > u8(4)) {{ u8(2) }} else {{ u8(0) }}; ','in an arm':lambda e:f'let v = if (c) {{ {e} }} else {{ {e} }}; '}
def programs():
    for place,(h,ch),(u,(ux,val,wr)),(g,G) in itertools.product(('locals','heap','given'),HOW.items(),USE.items(),GOES.items()):
        if place=='locals' and wr: continue
        mode='write' if wr else 'read'; ex=ux
        L=(lambda p:f'loan_read_ptr({p}) {{ |r| {ux} }}') if place=='locals' else (lambda p:f'loan_read(d) {{ |s| let r = ref_from_ptr({mode}, {p}, s); {ux} }}') if place=='heap' else (lambda p:f'{{ let r = ref_from_ptr({mode}, {p}, d); {ux} }}')
        e=L('p') if ch is not None else f'if (c) {{ {L("px")} }} else {{ {L("py")} }}'; e='{ '+e+' }' if ch is None and g=='condition' else e
        for bad in(0,1):
            k=[3 if c or h.startswith('one') else 5 for c in(1,0)]; v=[val(x) for x in k]; v=[(2 if x>4 else 0) for x in v] if g=='condition' else v
            if bad and (v[0]==v[1]): continue
            n=min(v)+1 if bad else 9; tab=f'let t_ = Array<u8,{n}>{{{", ".join(f"u8({i+20})" for i in range(n))}}}; let o_ = loan_read(t_) {{ |q| read(element(array_span(q), usize(v))) }}; '
            core=(ch or '')+G(e)+tab; N=lambda k:f'N {{ k: u8({k}), t: u8({k+1}) }}'; f=(PICK if h=='a function' else '')+'fn id(a: u8) -> u8 { a }\n'
            sel='if (s_ < u8(1)) { o_ } else { if (s_ < u8(2)) { xk } else { yk } }'
            if place=='locals': b='let x = '+N(3)+'; let y = '+N(5)+'; let px = loan_read(x) { |r| ptr_from_ref(r) }; let py = loan_read(y) { |r| ptr_from_ref(r) }; '+core+'let xk = loan_read(x) { |r| read(r@k) }; let yk = loan_read(y) { |r| read(r@k) }; '+sel
            else:
                if place=='given': f+='fn work(px: ptr<N>, py: ptr<N>, c: bool, d: ref<read,LifetimeDomain>) -> u8 { '+(ch or '')+G(e)+'v }\n'; core='let v = loan_read(d) { |s| work(px, py, c, s) }; '+tab
                E=lambda i:f'let e{i} = loan_exclusive_read(d) {{ |w| destroy(p{i}, w) }}; deallocate(m{i}, erase_slot<N>(e{i})); '
                A=lambda i,no:f'let g{i} = match try_allocate_one<N>() {{ None => {{ {no}finalize_domain(d); return u8(99); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{i}, raw: r{i} }} = g{i}; let i{i} = into_slot<N>(r{i}); let p{i} = loan_read(d) {{ |s| initialize(i{i}, {N(3 if i=="x" else 5)}, s) }}; '
                R=lambda i:f'let {i}k = loan_read(d) {{ |s| let w = ref_from_ptr(read, p{i}, s); read(w@k) }}; '
                b='let d = lifetime_domain(); '+A('x','')+A('y',E('x'))+core+R('x')+R('y')+E('x')+E('y')+'finalize_domain(d); '+sel
            want=[]
            for c in(1,0):
                xk,yk=3,5
                if wr:
                    if c or h.startswith('one'): xk=7
                    else: yk=7
                want+=[20+v[1-c],xk,yk]
            yield (place,h,u,g,'wrong' if bad else 'right'),H+f+'export(c) fn go(c: bool, s_: u8) -> u8 { '+b+' }\n',None if bad else want
def one(x):
    n,t,v=x; A=[]; run=''
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t)
        for i,c in enumerate(C):
            q=subprocess.run([c,'--check',d+'/a.nl'],capture_output=True,text=True); A.append('accepted' if q.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',q.stderr) or [0,f'?{q.returncode}'])[1])
            if q.returncode==0:
                q=subprocess.run([c,'--emit-c-library',f'l{i}','a.nl'],cwd=d,capture_output=True,text=True)
                if q.returncode: A[-1]='no C'
                elif i==0 and v:
                    open(d+'/m.c','w').write('#include <stdio.h>\n#include "l0.h"\nint main(void){for(int c=1;c>=0;c--)for(int s=0;s<3;s++)printf("%d ",(int)go(c,s));return 0;}\n')
                    q=subprocess.run('gcc -std=gnu17 -O1 -w -fsanitize=address,undefined -fsanitize-address-use-after-scope -fno-sanitize-recover=all m.c l0*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); run='ran' if q.stdout.split()==list(map(str,v)) and not q.returncode else 'DIFFERS '+q.stdout+str(v)+q.stderr[:80]
    return n,A,v is not None,run,t
if __name__=='__main__':
    keep=None; A=sys.argv[1:]
    if '--keep' in A: i=A.index('--keep'); keep=A[i+1]; del A[i:i+2]; os.makedirs(keep,exist_ok=True)
    C=list(map(os.path.abspath,A)); X=list(ThreadPoolExecutor(4).map(one,programs())); print('programs',len(X),'right',sum(x[2] for x in X))
    for i,c in enumerate(C):
        W=[x for x in X if not x[2] and x[1][i] in('accepted','no C')]; print(os.path.basename(c),'right',dict(collections.Counter(x[1][i] for x in X if x[2])),'| wrong',dict(collections.Counter(x[1][i] for x in X if not x[2])),'| WRONG ACCEPTED',len(W))
        for k in {x[1][i] for x in X if x[2]}-{'accepted'}:
            Z=[x for x in X if x[2] and x[1][i]==k]; print('   ',k,len(Z),*(' '.join(f'{a}:{b}' for a,b in collections.Counter(x[0][j] for x in Z).most_common(14))+' |' for j in range(4)))
            if keep: open(f'{keep}/{os.path.basename(c)}-{k.strip("?").replace(" ","_")}.nl','w').write(min(Z,key=lambda x:len(x[4]))[4])
    print('run',dict(collections.Counter(x[3] for x in X if x[3]).most_common(5)))
