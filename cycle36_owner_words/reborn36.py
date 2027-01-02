"""reborn36.py SEED COUNT COMPILER...: a function ends the root that it received, makes another one in its place, and goes on. Truth comes from a model."""
import sys,random,subprocess,os,re,collections
from concurrent.futures import ThreadPoolExecutor
H='''struct N { k: usize }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain }
fn close(o: Own) -> unit { let Own { r, a, d } = o; let e = loan_exclusive_read(d) { |x| destroy(r, x) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn fill(g: OneBacking, v: usize) -> Own { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let t = into_slot<N>(raw); let r = loan_read(d) { |s| initialize(t, N { k: v }, s) }; Own { r: r, a: allocation, d: d } }
'''
def gen(R):
    ops=[]
    for _ in range(R.randint(3,9)):
        ops.append(R.choices(['remake','remake_d','write','read','index','if_remake','if_write','oldread','olddomain','alias','call','if_d'],[5,5,4,3,2,2,2,.35,.35,.5,1,1])[0])
    return ops,[R.choice([1,2,9]) for _ in ops],R.choice(['own','parts','alias']),R.choice(['ok']*12+['leakd','open']),R.choice(['param','inline']),R.choice([0,0,0,1]),R.choice([0,0,1])
def build(c):
    ops,vals,form,end,where,after,idx=c; why=None
    def bad(w):
        nonlocal why; why=why or w
    n=0; r,d,a='r','d','a'; b=''; val={None}; old=[]; oldd=[]; known=None
    vs={1}            # values the root can hold at the caller of this test
    for op,v in zip(ops,vals):
        n+=1; E=lambda p,l,m,x: f'loan_read({l}) {{ |s{n}{x}| let q{n}{x} = ref_from_ptr({m}, {p}, s{n}{x}); '
        rd=lambda p,l,x='': f'let v{n}{x} = '+E(p,l,'read',x)+f'read(q{n}{x}@k) }}; '
        if op in('remake','remake_d'):
            b+=f'let e{n} = loan_exclusive_read({d}) {{ |x{n}| destroy({r}, x{n}) }}; '; nd=d
            if op=='remake_d': nd=f'd{n}'; b+=f'finalize_domain({d}); let {nd} = lifetime_domain(); '; oldd.append(d)
            b+=f'let r{n} = loan_read({nd}) {{ |s{n}| initialize(e{n}, N {{ k: usize({v}) }}, s{n}) }}; '
            old.append((r,d)); r,d=f'r{n}',nd; vs={v}
        elif op=='if_remake':
            b+=f'let r{n} = if (c) {{ let e{n} = loan_exclusive_read({d}) {{ |x{n}| destroy({r}, x{n}) }}; loan_read({d}) {{ |s{n}| initialize(e{n}, N {{ k: usize({v}) }}, s{n}) }} }} else {{ {r} }}; '
            old.append((r,d)); r=f'r{n}'; vs=vs|{v}
        elif op=='if_d':
            b+=f'let o{n} = if (c) {{ let e{n} = loan_exclusive_read({d}) {{ |x{n}| destroy({r}, x{n}) }}; finalize_domain({d}); let n{n} = lifetime_domain(); let t{n} = loan_read(n{n}) {{ |s{n}| initialize(e{n}, N {{ k: usize({v}) }}, s{n}) }}; Own {{ r: t{n}, a: {a}, d: n{n} }} }} else {{ Own {{ r: {r}, a: {a}, d: {d} }} }}; let Own {{ r: r{n}, a: a{n}, d: d{n} }} = o{n}; '
            old.append((r,d)); oldd.append(d); r,a,d=f'r{n}',f'a{n}',f'd{n}'; vs=vs|{v}
        elif op=='write': b+=E(r,d,'write','')+f'store(q{n}@k, usize({v})) }}; '; vs={v}
        elif op=='if_write': b+=f'if (c) {{ '+E(r,d,'write','')+f'store(q{n}@k, usize({v})) }} }} else {{ unit }}; '; vs=vs|{v}
        elif op=='read': b+=rd(r,d)
        elif op=='index':
            b+=rd(r,d)+f'let t{n} = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; let w{n} = loan_read(t{n}) {{ |z{n}| read(element(array_span(z{n}), v{n})) }}; '
            if max(vs)>3: bad('index')
        elif op=='oldread' and old: b+=rd(old[-1][0],d); bad('stale pointer')
        elif op=='olddomain' and oldd: b+=rd(r,oldd[-1]); bad('dead Domain')
        elif op=='alias' and form=='alias':
            b+=rd('p',d)
            if old: bad('stale alias')
        elif op=='call':
            b+=f'let o{n} = same(Own {{ r: {r}, a: {a}, d: {d} }}, usize({v})); let Own {{ r: r{n}, a: a{n}, d: d{n} }} = o{n}; '
            r,a,d=f'r{n}',f'a{n}',f'd{n}'; vs={v}
    if end=='leakd': b+='let zz = lifetime_domain(); '; bad('leak')
    ret=f'Own {{ r: {r}, a: {a}, d: {d} }}'
    if end=='open': b+=f'let ee = loan_exclusive_read({d}) {{ |x| destroy({r}, x) }}; '; bad('ended')
    sig={'own':'o: Own','parts':'r: ptr<N>, a: Allocation, d: LifetimeDomain','alias':'o: Own, p: ptr<N>'}[form]
    op='let Own { r, a, d } = o; ' if form!='parts' else ''
    same='fn same(o: Own, v: usize) -> Own { let Own { r, a, d } = o; loan_read(d) { |s| let q = ref_from_ptr(write, r, s); store(q@k, v) }; Own { r: r, a: a, d: d } }\n'
    s=H+same
    tail='close(m); '
    if idx:
        tail='let Own { r: mr, a: ma, d: md } = m; let mv = loan_read(md) { |s| let q = ref_from_ptr(read, mr, s); read(q@k) }; let mt = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let mw = loan_read(mt) { |z| read(element(array_span(z), mv)) }; close(Own { r: mr, a: ma, d: md }); '
        if max(vs)>3: bad('index after')
    if after:
        tail='let Own { r: mr, a: ma, d: md } = m; let ov = loan_read(md) { |s| let q = ref_from_ptr(read, pr, s); read(q@k) }; close(Own { r: mr, a: ma, d: md }); '
        if old: bad('stale at caller')
        if after and idx and why=='index after': why=None
    arg={'own':'o','parts':'pr, pa, pd','alias':'o, pr'}[form]
    op0='let Own { r: pr, a: pa, d: pd } = o0; '+('' if form=='parts' else 'let o = Own { r: pr, a: pa, d: pd }; ')
    if where=='param':
        s+=f'fn f({sig}, c: bool) -> Own {{ {op}{b}{ret} }}\n'; call=f'let m = f({arg}, c); '
    else:
        call=('let r = pr; let a = pa; let d = pd; ' if form=='parts' else 'let p = pr; '+op)+b+f'let m = {ret}; '
    s+=f'fn go(c: bool) -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ let o0 = fill(g, usize(1)); {op0}{call}{tail}unit }}, }} }}\nfn main() -> unit {{ go(true); go(false) }}\n'
    if where=='param' and why is None or why: pass
    return s,why
def truth(c): return build(c)[1]
def one(x):
    i,c,cs=x; s,t=build(c); f=f'/tmp/reb/{i}.nl'; open(f,'w').write(s); o=[]
    for b in cs:
        p=subprocess.run([b,'--check',f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); o.append('ok' if not p.returncode else m.group(1) if m else str(p.returncode))
    r=''
    if o[-1]=='ok' and (i%3==0 or t):
        x=f'/tmp/reb/{i}'
        q=subprocess.run(f'{cs[-1]} --emit-c17-to {x}.c {f} && clang -w -O0 -fsanitize=address,undefined {x}.c -o {x} && {x}; r=$?; rm -f {x} {x}.c; exit $r',shell=True,capture_output=True,text=True)
        r='ran' if not q.returncode else 'RUNFAIL '+q.stderr[:200]
    return i,c[4],t,o,r
if __name__=='__main__':
    os.makedirs('/tmp/reb',exist_ok=True); seed,n=int(sys.argv[1]),int(sys.argv[2]); cs=sys.argv[3:]
    T=collections.Counter(); ex={}
    with ThreadPoolExecutor(4) as E:
        for i,w,t,o,r in E.map(one,[(i,gen(random.Random(seed+i)),cs) for i in range(n)]):
            for b,x in zip(('old','new') if len(o)>1 else ('new',),o):
                k=(b,w,'bad' if t else 'good',x); T[k]+=1; ex.setdefault(k,i)
            if t and o[-1]=='ok': print('FALSE ACCEPT',i,w,t,o,r)
            if r: T[('run',r[:60])]+=1
            if len(o)>1 and o[0]=='ok' and o[1]!='ok': print('LOST',i,o)
    for k in sorted(T): print(k,T[k],ex.get(k,''))
