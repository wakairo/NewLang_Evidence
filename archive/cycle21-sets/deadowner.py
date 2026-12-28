"""deadowner.py OLD NEW SEED COUNT: an owner used wrongly (consumed twice, not consumed, consumed on one side, a loop left or continued without it) in an arm
that a relation of a function's result rules out (PR 2619 does not reopen bodies after such errors). What OLD takes and NEW refuses is lost. No truth: only a comparison."""
import sys,random,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
REL=[('if (x < y) { x } else { y }','{r} > x'),('if (x < y) { x } else { y }','{r} > y'),('x / usize(2)','{r} > x'),('if (x < y) { usize(0) } else { x - y }','{r} > x'),('if (x < y) { y } else { x }','{r} < x')]
FREE='let OneBacking {{ allocation: a{0}, raw: w{0} }} = {1}; deallocate(a{0}, w{0});'
def make(seed):
    r=random.Random(seed); body,c=r.choice(REL); q=c.format(r='r'); i=[0]
    def free(n): i[0]+=1; return FREE.format(i[0],n)
    level=r.randrange(3); o=['struct Node { payload: u8, }',f'fn g0(x: usize, y: usize) -> usize {{ {body} }}']+[f'fn g{l}(x: usize, y: usize) -> usize {{ let a = g{l-1}(y, x); g{l-1}(x, y) }}' for l in range(1,level+1)]
    pre=''.join(r.choice([f'let z{k} = g{level}(y, x); ',f'if (y > usize({k+2})) {{ let z{k} = g{level}(x, usize({k})); unit }} else {{ unit }}; ']) for k in range(r.choice((0,1,2,3))))+f'let r = g{level}(x, y); '
    if r.random()<.3: pre+=f'let k = {q}; '; q='k'
    s=r.randrange(8)
    if s==0: b=f'if ({q}) {{ {free("n")} {free("n")} return r; }} else {{ unit }}; {free("n")} r'            # twice in the dead arm
    elif s==1: b=f'if ({q}) {{ return r; }} else {{ unit }}; {free("n")} r'                                  # leaked by a return in it
    elif s==2: b=f'if ({q}) {{ {free("n")} unit }} else {{ unit }}; {free("n")} r'                           # consumed on one side
    elif s==3: b=f'{free("n")} if ({q}) {{ {free("n")} unit }} else {{ unit }}; r'                           # after it is gone
    elif s==4: b=f'let e = loop (j = usize(0)) {{ if ({q}) {{ {free("n")} break j; }} else {{ unit }}; if (j < usize(3)) {{ continue(j + usize(1)); }} else {{ break j; }} }}; {free("n")} e'
    elif s==5: b=f'let e = loop (j = usize(0)) {{ if ({q}) {{ {free("n")} unit }} else {{ unit }}; if (j < usize(3)) {{ continue(j + usize(1)); }} else {{ break j; }} }}; {free("n")} e'
    elif s==6: b=f'if ({q}) {{ let z = usize(0) - usize(1); unit }} else {{ unit }}; {free("n")} r'           # a number error: must be reopened
    else: b=f'if ({q}) {{ {free("n")} let z = usize(0) - usize(1); return r; }} else {{ unit }}; {free("n")} r'
    o.append(f'fn m(x: usize, y: usize) -> usize {{ {pre}match try_allocate_one<Node>() {{ None => {{ usize(0) }}, Some(n) => {{ {b} }}, }} }}')
    o.append('export(c) fn go(x: usize, y: usize) -> usize { m(x, y) }' if r.random()<.5 else 'fn main() -> unit { let a = m(usize(7), usize(3)); let b = m(usize(2), usize(9)); unit }')
    return s,'\n'.join(o)+'\n'
def one(i):
    s,t=make(i); R=[]
    for c in sys.argv[1:3]: q=subprocess.run([c,'--check','/dev/stdin'],input=t,capture_output=True,text=True); R.append((q.returncode,(q.stderr.split('[')+['']) [1].split(']')[0] if q.returncode else ''))
    return i,s,t,R
C=collections.defaultdict(collections.Counter); n=0
with ThreadPoolExecutor(3) as x:
    for i,s,t,(a,b) in x.map(one,[int(sys.argv[3])*1000000+k for k in range(int(sys.argv[4]))]):
        C[s][(a[1] or 'ok')+' -> '+(b[1] or 'ok')]+=1
        if (a[0]==0)!=(b[0]==0) and n<4: n+=1; print('DIFFERS',i,a,b); print(t)
for s in sorted(C): print(s,dict(C[s]))
