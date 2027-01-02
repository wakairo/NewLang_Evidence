"""sums36.py SEED COUNT COMPILER...: a sum whose variants carry owners, made on up to four paths and taken apart. Truth comes from running the model on all four inputs."""
import sys,random,subprocess,os,re,collections
from concurrent.futures import ThreadPoolExecutor
P='''struct N { k: usize }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain, n: usize }
struct Oth { r: ptr<N>, a: Allocation, d: LifetimeDomain, m: usize }
sum Got { A(Own), B(Own), C(usize), D, E(Oth), }
fn close(o: Own) -> unit { let Own { r, a, d, n } = o; let e = loan_exclusive_read(d) { |x| destroy(r, x) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn closeo(o: Oth) -> unit { let Oth { r, a, d, m } = o; let e = loan_exclusive_read(d) { |x| destroy(r, x) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn fill(g: OneBacking, v: usize) -> Own { let OneBacking { allocation, raw } = g; let d = lifetime_domain(); let t = into_slot<N>(raw); let r = loan_read(d) { |s| initialize(t, N { k: v }, s) }; Own { r: r, a: allocation, d: d, n: v } }
fn at(v: usize) -> unit { let t = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; if (v < usize(4)) { let w = loan_read(t) { |z| read(element(array_span(z), v)) }; unit } else { unit } }
'''
IDX='let t@ = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let w@ = loan_read(t@) { |z@| read(element(array_span(z@), v@)) }; '
U=[0]
def un(x):
    U[0]+=1; return x.replace('@',str(U[0]))
class Bad(Exception): pass
def gen(R):
    va,vb=R.choice([(1,2),(1,9),(9,1),(1,1)])
    leaves=[]; kinds='AB'*3+R.choice(['','','C','D','D','E'])
    for i in range(4):
        v=R.choice(kinds); w=R.choice('ab'); wr=R.choice([0,0,0,0,0,9,2]); leaves.append((v,w,wr,R.random()<.03,R.random()<.03))
    if R.random()<.4: leaves[1]=leaves[0]
    if R.random()<.5: leaves[3]=leaves[2]
    arms={}
    for v in 'ABCDE':
        ops=[]
        for _ in range(R.choice([0,0,0,1,1])):
            ops.append(R.choice(['own','own','own','n','n','c','ar' if R.random()<.5 else 'own','c']))
        arms[v]=(ops,R.choice(['ok']*14+['leak','twice']),R.random()<.06)
    after=R.choice([None]*30+['ar','br','g'])
    return va,vb,leaves,arms,after,R.choice(['helper','local','param','direct','remade'])
def leaf(l):
    v,w,wr,leak,both=l; o='b' if w=='a' else 'a'; s=''
    if wr: s+=f'let Own {{ r: r@, a: l@, d: d@, n: n@ }} = {w}; loan_read(d@) {{ |s@| let q@ = ref_from_ptr(write, r@, s@); store(q@!k, usize({wr})) }}; let {w}@ = Own {{ r: r@, a: l@, d: d@, n: n@ }}; '; s=un(s).replace('!','@'); w+=str(U[0])
    if not leak: s+=f'close({o}); '
    if v in 'AB': return s+f'Got::{v}({w})'
    if both: pass
    elif v=='E': return s+un(f'let Own {{ r: r@, a: l@, d: d@, n: n@ }} = {w}; Got::E(Oth {{ r: r@, a: l@, d: d@, m: n@ }})')
    else: s+=f'close({w}); '
    return s+('Got::C(usize(3))' if v=='C' else 'Got::D' if v=='D' else 'Got::D')
def text(c):
    va,vb,L,arms,after,form=c
    mk='if (c) { if (e) { %s } else { %s } } else { if (e) { %s } else { %s } }'%tuple(map(leaf,L))
    V=[v for v in 'ABCDE' if any(l[0]==v or l[4] and v=='D' and l[0] in 'CDE' for l in L)]
    if form=='remade' or len(V)==1: V=sorted(set(V)|set('AB'))
    s=P.replace('sum Got { A(Own), B(Own), C(usize), D, E(Oth), }','sum Got { '+' '.join({'A':'A(Own),','B':'B(Own),','C':'C(usize),','D':'D,','E':'E(Oth),'}[v] for v in V)+' }')+f'fn mk(a: Own, b: Own, c: bool, e: bool) -> Got {{ {mk} }}\n'
    def arm(v):
        ops,end,_=arms[v]; t=''; S='Own' if v in 'AB' else 'Oth'; m='n' if v in 'AB' else 'm'; cl='close' if v in 'AB' else 'closeo'
        own=v in 'ABE'
        if own: t+=f'let {S} {{ r, a: al, d, {m} }} = o; '
        for op in ops:
            if op=='own' and own: t+=un('let v@ = loan_read(d) { |s@| let q@ = ref_from_ptr(read, r, s@); read(q@!k) }; '+IDX)
            elif op=='n' and own: t+=un(f'let v@ = {m}; '+IDX)
            elif op in('ar','br') and own: t+=un(f'let v@ = loan_read(d) {{ |s@| let q@ = ref_from_ptr(read, {op}, s@); read(q@!k) }}; at(v@); ')
            elif op=='c' and v=='C': t+=un('let v@ = o; '+IDX)
        if own:
            t+=f'let o2 = {S} {{ r: r, a: al, d: d, {m}: {m} }}; '
            if end!='leak': t+=f'{cl}(o2); '
            if end=='twice': t+=f'{cl}(o2); '
        return f'{v}'+('' if v=='D' else '(o)')+f' => {{ {t}unit }},'
    M=lambda x:f'match {x} {{ '+' '.join(arm(v) for v in V)+' }'
    A={None:'','ar':'let x = lifetime_domain(); let v = loan_read(x) { |s| let q = ref_from_ptr(read, ar, s); read(q@k) }; finalize_domain(x); ','br':'let x = lifetime_domain(); let v = loan_read(x) { |s| let q = ref_from_ptr(read, br, s); read(q@k) }; finalize_domain(x); ','g':'let h = g; '}[after]
    sig='ar: ptr<N>, br: ptr<N>'
    needs=any(o in('ar','br') for v in V for o in arms[v][0]); sig=sig if needs else ''; pas='g, ar, br' if needs else 'g'
    if form=='param': s+=f'fn use(g: Got{', '*needs}{sig}) -> unit {{ {M("g")} }}\n'
    call='mk(a, b, c, e)' if form in('helper','param') else '{ '+mk+' }'
    if form=='direct': body=M(call.strip('{} ') if 0 else 'mk(a, b, c, e)')+'; '
    elif form=='param': body=f'let g = {call}; use({pas}); '
    elif form=='remade':
        RM=' '.join({'A':'A(o) => { Got::B(o) },','B':'B(o) => { Got::A(o) },','C':'C(o) => { Got::C(o) },','D':'D => { Got::D },','E':'E(o) => { Got::E(o) },'}[v] for v in V)
        body=f'let i = {mk}; let g = match i {{ {RM} }}; {M("g")}; '
    else: body=f'let g = {mk if form=="local" else call}; {M("g")}; '
    s+=f'''fn go(c: bool, e: bool) -> unit {{ let a0 = match try_allocate_one<N>() {{ None => {{ return unit; }}, Some(g) => {{ fill(g, usize({va})) }}, }};
 let b0 = match try_allocate_one<N>() {{ None => {{ close(a0); return unit; }}, Some(g) => {{ fill(g, usize({vb})) }}, }};
 let Own {{ r: ar, a: aa, d: ad, n: an }} = a0; let a = Own {{ r: ar, a: aa, d: ad, n: an }}; let Own {{ r: br, a: ba, d: bd, n: bn }} = b0; let b = Own {{ r: br, a: ba, d: bd, n: bn }};
 {body}{A}unit }}
fn main() -> unit {{ go(true, true); go(true, false); go(false, true); go(false, false) }}
'''
    return s.replace('!k','@k')
def truth(c):
    va,vb,L,arms,after,form=c; why=None
    reach=set()
    for l in L:
        v,w,wr,leak,both=l; val={'a':va,'b':vb}; n=dict(val)
        if leak: why=why or 'leak other'
        if v in 'CD' and both: why=why or 'leak both'
        if v=='E' and both: return 'leak both'
        if wr: val[w]=wr
        u={'A':'B','B':'A'}.get(v,v) if form=='remade' else v
        ops,end,_=arms[u]; own=v in 'ABE'
        for op in ops:
            if op=='own' and own and val[w]>=4: why=why or 'index'
            if op=='n' and own and n[w]>=4: why=why or 'index'
            if op in('ar','br') and own and op[0]!=w: why=why or 'stale'
        if own and end!='ok': why=why or end
    # a fault in an arm that no path takes is still a fault of ownership
    vs={l[0] for l in L}; vs=vs|set('AB') if form=='remade' or len(vs|({'D'} if any(l[4] and l[0] in 'CDE' for l in L) else set()))==1 else vs
    for v in vs&set('ABE'):
        if arms[v][1]!='ok': why=why or 'arm '+arms[v][1]
    if after: why=why or 'after '+after
    return why
def one(a):
    i,c,cs=a; f=f'/tmp/sums/{i}.nl'; open(f,'w').write(text(c)); o=[]
    for b in cs:
        p=subprocess.run([b,'--check',f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); o.append('ok' if not p.returncode else m.group(1) if m else str(p.returncode))
    r=''
    if o[-1]=='ok' and i%3==0:
        x=f'/tmp/sums/{i}'
        q=subprocess.run(f'{cs[-1]} --emit-c17-to {x}.c {f} && clang -w -O0 -fsanitize=address,undefined {x}.c -o {x} && {x}; r=$?; rm -f {x} {x}.c; exit $r',shell=True,capture_output=True,text=True)
        r='ran' if not q.returncode else 'RUNFAIL '+q.stderr[:200]
    return i,truth(c),o,r
if __name__=='__main__':
    os.makedirs('/tmp/sums',exist_ok=True); seed,n=int(sys.argv[1]),int(sys.argv[2]); cs=sys.argv[3:]
    T=collections.Counter(); ex={}
    with ThreadPoolExecutor(4) as E:
        for i,t,o,r in E.map(one,[(i,gen(random.Random(seed+i)),cs) for i in range(n)]):
            for b,x in zip(('old','new') if len(o)>1 else ('new',),o):
                k=(b,'bad' if t else 'good',x); T[k]+=1; ex.setdefault(k,i)
            if t and o[-1]=='ok': print('FALSE ACCEPT',i,t,o)
            if r: T[('run',r[:60])]+=1
            if len(o)>1 and o[0]=='ok'!=o[1]: print('LOST',i,o)
    for k in sorted(T): print(k,T[k],ex.get(k,''))
