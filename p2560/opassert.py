# `assert(E); X`, `if (E) {X}` and `if (!{E}) {..} else {X}` give X the same facts;
# assert(E) itself asks for what `let r = E` asks for
import random,subprocess,sys,collections
from multiprocessing import Pool
import opmeaning as o
P='fn f(a: usize, b: usize, c: usize, x: m32, y: m32, z: m32, u: u32, v: u32, w: u32, p: bool, q: bool) -> usize { '
def ask(b): return o.code(subprocess.run([o.B,'--check','/dev/stdin'],input=P+b+' }\n',capture_output=True,text=True).stderr)
def small(r,d):
    t=lambda k: ('v',r.choice('abc')) if k==0 or r.random()<.5 else (r.choice('+-*/%'),t(k-1),('v',r.choice('abc')) if r.random()<.5 else ('n','usize',r.randint(0,4)))
    if d==0 or r.random()<.35: return (r.choice(['==','!=','<','>','<=','>=']),t(1),t(1)) if r.random()<.9 else ('v','p')
    if r.random()<.3: return ('!',small(r,d-1))
    return (r.choice(['&&','||','&&']),small(r,d-1),small(r,d-1))
def go(seed):
    r=random.Random(seed); e=o.pank(small(r,2),0); x=r.choice(['a - b','a / b','b - c','a + b','a - b - c','a % c'])
    pre='' if r.random()<.3 else 'assert(a <= usize(9) && b <= usize(9) && c <= usize(9)); '
    l,s=ask(pre+f'let r = {e}; a'),ask(pre+f'assert({e}); a')
    if l!=s: return 'OWN',l,s,pre,e
    if l!='ok': return 'refused',l
    k=[ask(pre+f'assert({e}); {x}'),ask(pre+f'if ({e}) {{ {x} }} else {{ a }}'),ask(pre+f'if (!{{ {e} }}) {{ a }} else {{ {x} }}'),ask(pre+f'let r = !{{ {e} }}; if (!r) {{ {x} }} else {{ a }}')]
    if len(set(k))>1: return 'FACT',k,pre,e,x
    return 'same',k[0]
if __name__=='__main__':
    with Pool(4) as Q: R=Q.map(go,range(int(sys.argv[1])),20)
    print(collections.Counter(x[0] for x in R)); print(collections.Counter(x[1] for x in R if x[0]=='same'),collections.Counter(x[1] for x in R if x[0]=='refused'))
    for x in [x for x in R if x[0] not in('same','refused')][:14]: print(x)
