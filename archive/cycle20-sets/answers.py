"""answers.py COMPILER SEED COUNT [--base COMPILER]: calls whose arguments are calls that were checked before, so that their answers are used again (#2609).
Functions of two usize, with and without tests before their arithmetic, are called with each other's results, up to three deep; the same calls come twice or
more. Half of the programs also hold many calls (about 2,600), so that a second check without answers meets the limit. Truth and values: this file
computes every n from 0 to 599 and the largest ones, and the small functions only look at n % 1..10 and n > 0..99. The accepted ones run as C (UBSan) for the same n."""
import sys,random,subprocess,tempfile,pathlib,collections,re
from concurrent.futures import ThreadPoolExecutor
M=2**64; NS=[*range(600),M-2,M-1]
class Bad(Exception): pass
def low(v):
    if not 0<=v<M: raise Bad
    return v
def div(a,b):
    if b==0: raise Bad
    return a//b
TWO={'larger':('if (a > b) { return a; } else { unit }; b',max),'smaller':('if (a < b) { a } else { b }',min),'gap':('if (a > b) { a - b } else { b - a }',lambda a,b:abs(a-b)),
 'first':('if (b == usize(0)) { return usize(0); } else { unit }; a',lambda a,b:a if b else 0),'sum':('if (a > usize(100000) || b > usize(100000)) { return usize(7); } else { unit }; a + b',lambda a,b:7 if a>100000 or b>100000 else a+b),
 'part':('if (b == usize(0)) { return a; } else { unit }; a / b',lambda a,b:a//b if b else a),'rawadd':('a + b',lambda a,b:low(a+b)),'rawsub':('a - b',lambda a,b:low(a-b)),'rawdiv':('a / b',div)}
def make(seed):
    r=random.Random(f'answers{seed}'); T=[]; F={}
    for i in range(3):
        k,c,d=r.randrange(1,11),r.randrange(9),r.randrange(9)
        if r.random()<.5: T.append(f'fn one{i}(n: usize) -> usize {{ n % usize({k}) + usize({c}) }}'); F[f'one{i}']=lambda n,k=k,c=c:n%k+c
        else: q=r.randrange(100); T.append(f'fn one{i}(n: usize) -> usize {{ if (n > usize({q})) {{ return usize({c}); }} else {{ unit }}; usize({d}) }}'); F[f'one{i}']=lambda n,q=q,c=c,d=d:c if n>q else d
    raw=r.random()<.6; two=r.sample([k for k in TWO if raw or not k.startswith('raw')],4); T+=[f'fn {k}(a: usize, b: usize) -> usize {{ {TWO[k][0]} }}' for k in two]
    def ex(d,p):
        if d==0 or r.random()<.15: k=r.choice(list(F)); return f'{k}(n)',F[k]
        if p and r.random()<.3: return r.choice(p)
        k=r.choice(two); (x,f),(y,g)=ex(d-1,p),ex(d-1,p); h=TWO[k][1]; return f'{k}({x}, {y})',lambda n:h(f(n),g(n))
    P=[]; L=[]
    for i in range(r.randrange(3,7)): e=ex(r.choice((1,2,2,3)),P); P.append(e); L.append(e)
    r.random()<.8 and L.append(r.choice(L))
    big=r.random()<.5
    if big: T+=[f'fn s8(n: usize) -> usize {{ {" ".join(f"let a{i} = one0(n);" for i in range(8))} a7 }}',f'fn s64(n: usize) -> usize {{ {" ".join(f"let a{i} = s8(n);" for i in range(8))} a7 }}',f'fn s512(n: usize) -> usize {{ {" ".join(f"let a{i} = s64(n);" for i in range(8))} a7 }}']
    B=''.join(f'    let v{i} = {t};\n' for i,(t,_) in enumerate(L)); pad=''.join(f'    let p{i} = s512(n);\n' for i in range(5)) if big else ''
    res=' + '.join(f'v{i} % usize(1000)' for i in range(len(L))); text='\n'.join(T)+f'\nexport(c) fn go(n: usize) -> usize {{\n{pad}{B}    {res}\n}}\n'
    try: want=[sum(f(n)%1000 for _,f in L) for n in NS]
    except Bad: want=None
    return text,want,big
def run(c,seed,emit):
    t,want,big=make(seed)
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d)/'a.nl').write_text(t); q=subprocess.run([c,'--emit-c-library','lib','a.nl'],cwd=d,capture_output=True,text=True)
        if q.returncode: m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return want is not None,big,m[1] if m and q.returncode==3 else f'CRASH{q.returncode}',None
        if want is None or not emit: return want is not None,big,'ok',None
        (pathlib.Path(d)/'m.c').write_text('#include <stdio.h>\n#include <stdint.h>\n#include <stddef.h>\n#include "lib.h"\nint main(void){ for(size_t n=0;n<600;n++)printf("%zu\\n",(size_t)go(n)); printf("%zu\\n%zu\\n",(size_t)go(SIZE_MAX-1),(size_t)go(SIZE_MAX)); }\n')
        b=subprocess.run(['gcc','-std=c17','-O1','-fsanitize=undefined','-fno-sanitize-recover=all','m.c','lib.c','-o','x'],cwd=d,capture_output=True,text=True); x=subprocess.run(['./x'],cwd=d,capture_output=True,text=True) if not b.returncode else None
        return True,big,'ok','right' if x and not x.returncode and [int(z) for z in x.stdout.split()]==want else 'WRONG'
if __name__=='__main__':
    c,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[5] if '--base' in sys.argv else None
    with ThreadPoolExecutor(4) as x: R=list(x.map(lambda i:run(c,f'{s}/{i}',True),range(n))); B=list(x.map(lambda i:run(base,f'{s}/{i}',False),range(n))) if base else None
    for g in(True,False):
        for big in(False,True): print('good' if g else 'broken','large' if big else 'small',dict(collections.Counter(r[2] for r in R if r[:2]==(g,big))),'base',dict(collections.Counter(r[2] for r in B if r[:2]==(g,big))) if B else '')
    print('FALSE',[i for i,r in enumerate(R) if not r[0] and r[2]=='ok'][:9],'NATIVE',dict(collections.Counter(r[3] for r in R if r[3])),'LOST',[i for i,(a,b) in enumerate(zip(R,B or [])) if b[2]=='ok' and a[2]!='ok'][:9])
