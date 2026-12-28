"""chain.py COMPILERS SEED COUNT [--jobs N] [--limit SECONDS] [--keep DIR]: chains of functions in which every level asks the level below several times, and stands on
a relation of its result (#2596, PR 2619, PR 2620). COMPILERS: one or more, with commas; the first is the base.
The relation always holds, so the arm `if (r > x) {...}` never runs, and an error in it does no harm: such a program is right. In one of three programs one such
condition is replaced by one that can be true (`r == x`): a definition with an error that some argument reaches, so it must be refused
(never `assert(false)`: a reachable one may be accepted, because it stops the program in a defined way).
Shown: for each compiler, right ones accepted, wrong ones accepted, lost against the base, seconds on what both take and on the rest, the slowest."""
import sys,random,subprocess,time,collections,pathlib
from concurrent.futures import ThreadPoolExecutor
REL=[('if (x < y) { x } else { y }','{r} > x'),('if (x < y) { x } else { y }','{r} > y'),('x / usize(2)','{r} > x'),('if (x < y) { usize(0) } else { x - y }','{r} > x'),
('if (y == usize(0)) { usize(0) } else { x % y }','{r} > x'),('loop (i = usize(0)) { if (i < x) { continue(i + usize(1)); } else { break i; } }','{r} > x')]
ERR=['let z = usize(0) - usize(1);','let z = usize(18446744073709551615) + usize(1);','let z = usize(1) / usize(0);','assert(false);']
def make(seed):
    r=random.Random(seed); body,cond=r.choice(REL); L=r.choice((1,2,2,3,3,4,5)); bad=r.randrange(L) if r.random()<1/3 else None
    o=[f'fn g0(x: usize, y: usize) -> usize {{ {body} }}']
    for l in range(1,L+1):
        c=f'g{l-1}'; b=''
        for i in range(r.choice((0,1,2,3,5))):
            a=r.choice(('y, x','x, x','x, y',f'y, usize({r.randrange(9)})')); b+=f'  let v{i} = {c}({a});\n'
            if r.random()<.6: b+=f'  if (v{i} < usize({r.randrange(1,9)})) {{ let w = v{i} + usize(1); unit }} else {{ unit }};\n'
        q=cond.format(r='r')
        if bad==l-1: q='r == x' if body!='x / usize(2)' else 'r == usize(3)'
        a=f'if ({q}) {{ {r.choice(ERR[:3] if bad==l-1 else ERR)} unit }} else {{ unit }};'
        if r.random()<.25: a=f'loop (j = usize(0)) {{ if (j < usize(3)) {{ {a} continue(j + usize(1)); }} else {{ break unit; }} }};'
        o.append(f'fn g{l}(x: usize, y: usize) -> usize {{\n{b}  let r = {c}(x, y);\n  {a}\n  r\n}}')
    o.append(f'fn main() -> unit {{ let a = g{L}(usize(7), usize(3)); let b = g{L}(usize(2), usize(9)); unit }}' if r.random()<.5 else f'export(c) fn go(x: usize, y: usize) -> usize {{ g{L}(x, y) }}')
    return '\n'.join(o)+'\n',bad is None
def main():
    v=sys.argv[1:]; opt={'--jobs':'4','--limit':'60','--keep':''}
    for k in opt:
        if k in v: i=v.index(k); opt[k]=v[i+1]; del v[i:i+2]
    B=v[0].split(','); T={b:collections.Counter() for b in B}; top={b:(0,0) for b in B}; codes={b:collections.Counter() for b in B}
    def one(s):
        t,ok=make(s); R=[]
        for b in B:
            a=time.time()
            try: q=subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=float(opt['--limit'])); e=(q.stderr.split('[')+[''])[1].split(']')[0]; R.append((q.returncode,time.time()-a,q.stderr.split(': ')[1].split('[')[0]+' '+e if q.returncode else ''))
            except subprocess.TimeoutExpired: R.append((-1,time.time()-a,'TIME'))
        return s,t,ok,R
    with ThreadPoolExecutor(int(opt['--jobs'])) as x: A=list(x.map(one,[int(v[1])*1000000+i for i in range(int(v[2]))]))
    for s,t,ok,R in A:
        both=all(r[0]==0 for r in R)
        for b,r in zip(B,R):
            c=T[b]; acc=r[0]==0; c['right']+=ok; c['right accepted']+=ok and acc; c['WRONG ACCEPTED']+=(not ok) and acc; c['LOST']+=R[0][0]==0 and not acc; c['s taken by all']+=both*r[1]; c['s others']+=(not both)*r[1]; c['odd exit']+=r[0] not in(0,3,-1)
            if r[1]>top[b][0]: top[b]=(r[1],s)
            if ok and not acc: codes[b][r[2]]+=1
            if opt['--keep'] and ((not ok and acc) or (R[0][0]==0 and not acc)): pathlib.Path(opt['--keep']).mkdir(exist_ok=True,parents=True); (pathlib.Path(opt['--keep'])/f'{pathlib.Path(b).name}-{s}.nl').write_text(t)
    for b in B: print(pathlib.Path(b).name,{k:round(x,1) for k,x in T[b].items()},'slowest %.1f s (%d)'%top[b],'| right but refused:',dict(codes[b]))
if __name__=='__main__': main()
