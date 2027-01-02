"""uintptr with functions, asserts and comparisons: an expected value for each, refused when it leaves the range."""
import random,subprocess,os,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
os.environ['PATH']='/tmp/w/bin14:'+os.environ['PATH'];N=sys.argv[1];M=2**64-1;D='/tmp/t35/co';os.makedirs(D,exist_ok=True)
def prog(s):
    r=random.Random(s);L=[];env=[];bad=None
    c=lambda:r.choice([0,1,7,64,1000,4096,2**32,M,M-1,M-64,r.randrange(M)])
    fns='fn same(n: usize) -> usize {\n    n\n}\n'
    for i in range(r.randint(1,3)):
        v=c();L.append(f'let c{i} = usize({v});\n    let b{i} = uintptr(c{i});');env.append((f'b{i}',v))
    for i in range(r.randint(2,6)):
        n,v=r.choice(env);k=r.choice('+-%TTcu');x=f'x{i}'
        if k in'+-':
            w=c() if r.random()<.5 else r.choice([0,1,8]);z=v+w if k=='+' else v-w
            L.append(f'let d{i} = usize({w});\n    let {x} = {n} {k} d{i};')
            if not 0<=z<=M: bad=bad or k;break
            env.append((x,z))
        elif k=='%':
            w=r.choice([1,2,16,4096]);L+=[f'let {x} = {n} % usize({w});',f'assert({x} == usize({v%w}));']
        elif k=='t':L.append(f'let {x} = {n};');env.append((x,v))
        elif k=='T':L.append(f'let u{i} = usize({n});\n    let w{i} = same(u{i});\n    let {x} = uintptr(w{i});');env.append((x,v))
        elif k=='c':
            m,u=r.choice(env);o=r.choice(['==','!=']);e=(v==u)==(o=='==')
            L+=[f'let {x} = {n} {o} {m};',f'let e{i} = {x} == {str(e).lower()};' if 0 else f'let y{i} = if ({x}) {{ u8(1) }} else {{ u8(0) }};',f'assert(y{i} == u8({int(e)}));']
        else:L+=[f'let {x} = usize({n});',f'assert({x} == usize({v}));']
    return fns+'\nfn main() -> unit {\n'+''.join('    '+l+'\n' for l in L)+'    unit\n}\n',bad
def go(s):
    t,bad=prog(s);b=f'{D}/{s}';open(b+'.nl','w').write(t)
    p=subprocess.run([N,'--check',b+'.nl'],capture_output=True,text=True)
    q=subprocess.run([N,'--emit-c17-to',b+'.c',b+'.nl'],capture_output=True,text=True)
    if q.returncode:return ('bad' if bad else 'good',p.returncode,q.returncode,q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else '')
    subprocess.run(['gcc','-std=c17','-O1','-Wall','-Werror','-fsanitize=address,undefined',b+'.c','-o',b],check=True)
    x=subprocess.run([b],capture_output=True).returncode;os.remove(b)
    return ('bad' if bad else 'good',p.returncode,q.returncode,'ran' if x==0 else 'WRONG')
with ThreadPoolExecutor(4) as p:print(*sorted(Counter(p.map(go,range(int(sys.argv[2])))).items()),sep='\n')
