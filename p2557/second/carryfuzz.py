"""carryfuzz.py NEWLANGC SEED N: the same random body with owners captured from outside, and with owners carried by the loop.
The verdicts have to agree. An accepted pair runs under ASan, and both print the same trace of the values."""
import random,subprocess,sys,tempfile,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
C,SEED,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def body(r,depth=0):
    L=[]
    for _ in range(r.randint(1,4)):
        k=r.randrange(9);v=f'v{r.randrange(10**6)}'
        if k<2:L.append(f'let {v} = loan_read(life) {{ |s| let w = ref_from_ptr(read, cell, s); read(w) }}; '+r.choice(['',f'let q{v} = {v} - u8({r.choice([0,1,2])}); ',f'assert({v} <= u8(9)); ',f'if ({v} < u8(200)) {{ loan_read(life) {{ |s| let w = ref_from_ptr(write, cell, s); store(w, {v} + u8(1)) }} }} else {{ unit }}; ']))
        elif k<4:L.append(f'loan_read(life) {{ |s| let w = ref_from_ptr(write, cell, s); store(w, u8({r.randrange(5)})) }}; ')
        elif k==4:L.append(f'let {v} = usize(3) + i; 'if r.random()<.2 else f'loan_write(acc) {{ |w| store(w, i) }}; ')
        elif k==5 and depth<2:L.append(f'if (i == usize({r.randrange(4)})) {{ {body(r,depth+1)} unit }} else {{ {body(r,depth+1)} unit }}; ')
        elif k==6 and r.random()<.25:L.append('let t = loan_exclusive_read(life) { |z| destroy(cell, z) }; let cell = loan_read(life) { |s| initialize(t, u8(1), s) }; ')
        elif k==7:L.append(f'let life = {{ life }}; ' if r.random()<.0 else f'loop () {{ loan_read(life) {{ |s| let w = ref_from_ptr(write, cell, s); store(w, u8({r.randrange(9)})) }}; break unit; }}; ')
        elif k==8:L.append(f'let {v} = acc; if ({v} < n) {{ let z{v} = n - {v}; unit }} else {{ unit }}; ')
    return ''.join(L)
def prog(b,carry,z,end):
    P=[('i','usize(0)','i + usize(1)')]+([('life','life','life'),('al','al','al')] if carry else []);z.shuffle(P)
    e="let taken = loan_exclusive_read(life) { |z| destroy(cell, z) }; finalize_domain(life); deallocate(al, erase_slot<u8>(taken)); "
    return ("fn work(n: usize) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: al, raw: r } = g; let slot = into_slot<u8>(r); let life = lifetime_domain(); let cell = loan_read(life) { |s| initialize(slot, u8(2), s) }; let acc = usize(0); "
    "loop ("+', '.join(f'{a} = {b_}' for a,b_,_ in P)+") { if (i < n) { "+b+"continue("+', '.join(c for *_,c in P)+"); } else { "+end+"let v = loan_read(life) { |s| let w = ref_from_ptr(read, cell, s); read(w) }; "+e+"return v; } } } } }\n"
    "fn main() -> unit { "+''.join(f"let r{k} = work(usize({k})); assert(r{k} == u8(@{k})); " for k in (0,1,3,5))+"unit }\n")
def build(t,d,n):
    f=d/f'{n}.nl';f.write_text(t);e=subprocess.run([C,f],capture_output=True,text=True)
    if e.returncode:return None,e.stderr
    return e.stdout,''
def one(i):
    r=random.Random(f'{SEED}/{i}');b=body(r);end='' if r.random()<.6 else body(r,1)
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);out=[]
        T=[prog(b,c,random.Random(i),end) for c in (0,1)]
        # the asserts of main become a print of the results
        for n,t in enumerate(T):
            f=d/f'{n}.nl';import re
            t=re.sub(r'@\d','0',t);f.write_text(t)
            k=subprocess.run([C,'--check',f],capture_output=True,text=True);code=k.stderr.split('[')[1].split(']')[0] if k.returncode else 'ok'
            if k.returncode: out.append((code,''));continue
            e=subprocess.run([C,f],capture_output=True,text=True)
            if e.returncode: out.append(('NO C',''));continue
            src=re.sub(r'if \(!\((nl_binary_\d+)\)\) \{\n\s*fputs\("NewLang: assertion failed\\n", stderr\);\n\s*abort\(\);',r'if (!(\1)) { printf("no ");',e.stdout)
            src=re.sub(r'(static uint8_t nl_fn_\d+\(const size_t nl_local_\d+\)\n\{)',r'\1',src)
            src=re.sub(r'(const uint8_t (nl_call_\d+) = nl_fn_\d+\([^;]*\);)',r'\1 printf("%d ", \2);',src)
            c=d/f'{n}.c';c.write_text(src);g=subprocess.run(['clang','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',c,'-o',c.with_suffix('')],capture_output=True,text=True)
            if g.returncode: out.append(('C ERROR',g.stderr[:300]));continue
            x=subprocess.run([c.with_suffix('')],capture_output=True,text=True,timeout=20);out.append((f'run {x.returncode}',x.stdout+x.stderr[:200]))
        return (out[0][0],out[1][0],out[0]==out[1] or (out[0][0][:3]!='run' and out[0][0]==out[1][0])),T,out
with ThreadPoolExecutor(3) as x:R=list(x.map(one,range(N)))
print(collections.Counter(a for a,_,_ in R))
for a,T,o in R:
    if not a[2] or 'NO C' in a or 'C ERROR' in a or (a[0].startswith('run') and a[0]!='run 0'):print(a,*T,o,sep='\n');break
print([o for a,_,o in R if a[0]=='run 0'][:3])
