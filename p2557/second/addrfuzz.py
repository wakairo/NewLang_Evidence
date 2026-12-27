"""addrfuzz.py NEWLANGC SEED N: random programs that carry addresses. A model with names of objects decides every ==."""
import random,subprocess,sys,tempfile,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
C,SEED,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
D='''struct Pair { x: u32, y: u8 }
struct Seen { n: u8, at: addr, m: u8 }
sum May { No, At(addr) }
fn id(a: addr) -> addr { a }
fn pick(a: addr, b: addr, c: bool) -> addr { if (c) { a } else { b } }
fn back(m: May, d: addr) -> addr { match m { No => { d }, At(v) => { v }, } }
fn swap2(a: addr, b: addr, n: usize) -> addr { loop (i = usize(0), x = a, y = b) { if (i < n) { continue(i + usize(1), y, x); } else { break x; } } }
fn of32(p: ptr<u32>) -> addr { addr(p) }
fn ofpair(p: ptr<Pair>) -> addr { addr(p) }
fn field(s: ref<read,Seen>) -> addr { let t = read(s); t@at }
fn put(w: ref<write,Seen>, a: addr) -> unit { store(w, Seen { n: u8(1), at: a, m: u8(2) }) }
'''
def prog(r):
    L=[];A={};P={}
    k=r.randint(2,4)
    for i in range(k):
        t=r.choice(['u32','Pair','u8','i64']);v={'u32':'u32(1)','Pair':'Pair { x: u32(1), y: u8(1) }','u8':'u8(1)','i64':'i64(1)'}[t]
        L+=[f'let o{i} = {v};',f'let p{i} = loan_read(o{i}) {{ |r| ptr_from_ref(r) }};'];P[f'p{i}']=(t,i)
    n=0
    def new(e,v):
        nonlocal n
        L.append(f'let a{n} = {e};');A[f'a{n}']=v;n+=1
    for p,(t,i) in P.items(): new({'u32':f'of32({p})','Pair':f'ofpair({p})'}.get(t) if t in('u32','Pair') and r.random()<.6 else f'addr({p})',i)
    for _ in range(r.randint(3,10)):
        a,b=r.choice(list(A)),r.choice(list(A));z=r.randrange(9);q=n
        if z==0:new(f'id({a})',A[a])
        elif z==1:
            c=r.random()<.5;new(f'pick({a}, {b}, {str(c).lower()})',A[a] if c else A[b])
        elif z==2:
            c=r.random()<.5;new(f'back(May::At({a}), {b})' if c else f'back(May::No, {b})',A[a] if c else A[b])
        elif z==3:
            m=r.randint(0,5);new(f'swap2({a}, {b}, usize({m}))',A[b] if m%2 else A[a])
        elif z==4:
            L.append(f'let s{q} = Seen {{ n: u8(9), at: {a}, m: u8(8) }};');new(r.choice([f's{q}@at',f'loan_read(s{q}) {{ |r| field(r) }}']),A[a])
        elif z==5:
            L.append(f'let s{q} = Seen {{ n: u8(9), at: {a}, m: u8(8) }}; loan_write(s{q}) {{ |w| put(w, {b}) }};');new(f'loan_read(s{q}) {{ |r| field(r) }}',A[b])
        elif z==6:
            L.append(f'let s{q} = Array<addr,2>{{{a}, {b}}};');c=r.randrange(2);new(f'loan_read(s{q}) {{ |r| let v = array_span(r); let e = element(v, usize({c})); read(e) }}',A[b] if c else A[a])
        elif z==7:
            c=A[a]==A[b];new(f'{{ if ({a} == {b}) {{ {a} }} else {{ id({b}) }} }}',A[b])
        else:
            p,(t,i)=r.choice(list(P.items()));new(f'addr({p})',i)
    for _ in range(6):
        a,b=r.choice(list(A)),r.choice(list(A));L.append(f'assert({a} {"==" if A[a]==A[b] else "!="} {b});')
    return D+'fn main() -> unit {\n    '+'\n    '.join(L)+'\n    unit\n}\n'
def one(i):
    r=random.Random(f'{SEED}/{i}');t=prog(r)
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'a.nl';f.write_text(t);c=Path(d)/'a.c'
        k=subprocess.run([C,'--check',f],capture_output=True,text=True)
        if k.returncode:return 'refused '+k.stderr.split('[')[1].split(']')[0],t,k.stderr
        e=subprocess.run([C,f],capture_output=True,text=True)
        if e.returncode:return 'NO C',t,e.stderr
        c.write_text(e.stdout);g=subprocess.run(['clang','-std=c17','-Wall','-Wextra','-Werror','-Wno-unused','-Wno-tautological-compare','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',c,'-o',c.with_suffix('')],capture_output=True,text=True)
        if g.returncode:return 'C ERROR',t,g.stderr
        x=subprocess.run([c.with_suffix('')],capture_output=True,text=True)
        return ('ok' if not x.returncode else 'WRONG'),t,x.stderr
with ThreadPoolExecutor(3) as x:
    R=list(x.map(one,range(N)))
print(collections.Counter(a for a,_,_ in R))
for a,t,e in R:
    if a!='ok':print(a,t[len(D):],e[:400]);break
