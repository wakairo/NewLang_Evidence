"""more.py COMPILER...: pairs for what the axes of own36.py leave out. Each pair is one caller and two helpers of one type (#2596, cycle 36)."""
import sys,subprocess,re,os
O='Option<ptr<N>>'; P=f'''struct N {{ k: usize, next: {O} }}
struct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain }}
struct Part {{ r: ptr<N>, a: Allocation }}
sum Got {{ No(Own), Yes(Own) }}
fn close(o: Own) -> unit {{ let Own {{ r, a, d }} = o; let e = loan_exclusive_read(d) {{ |x| destroy(r, x) }}; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }}
fn coin() -> bool {{ match try_allocate_one<u8>() {{ None => {{ false }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; deallocate(allocation, raw); true }}, }} }}
fn fill(g: OneBacking, v: usize, n: {O}) -> Own {{ let OneBacking {{ allocation, raw }} = g; let d = lifetime_domain(); let t = into_slot<N>(raw); let r = loan_read(d) {{ |s| initialize(t, N {{ k: v, next: n }}, s) }}; Own {{ r: r, a: allocation, d: d }} }}
fn pick(a: Own, b: Own) -> Own {{ if (coin()) {{ close(b); a }} else {{ close(a); b }} }}
'''
def two(body,els='unit'):
    return f'''fn main() -> unit {{ let a = match try_allocate_one<N>() {{ None => {{ return unit; }}, Some(g) => {{ fill(g, usize(1), {O}::None) }}, }};
 let b = match try_allocate_one<N>() {{ None => {{ close(a); return unit; }}, Some(g) => {{ fill(g, usize(2), {O}::None) }}, }}; {body} }}
'''
U='let Own { r: ar, a: aa, d: ad } = a; let a1 = Own { r: ar, a: aa, d: ad }; let b1 = b; '
def see(o,p,name): return f'let Own {{ r: {name}r, a: {name}a, d: {name}d }} = {o}; let v = loan_read({name}d) {{ |s| let q = ref_from_ptr(read, {p}, s); read(q@k) }}; close(Own {{ r: {name}r, a: {name}a, d: {name}d }}); '
ARR='let t = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let w = loan_read(t) { |z| read(element(array_span(z), v)) }; '
A=[]
def pair(n,caller,right,wrong): A.append((n,'right',P+right+caller)); A.append((n,'wrong',P+wrong+caller))
pair('which variant still has the first',two(U+'match f(a1, b1) { No(o) => { close(o) }, Yes(o) => { '+see('o','ar','x')+'unit }, }'),
 'fn f(a: Own, b: Own) -> Got { if (coin()) { close(b); Got::Yes(a) } else { close(a); Got::No(b) } }\n','fn f(a: Own, b: Own) -> Got { if (coin()) { close(b); Got::No(a) } else { close(a); Got::Yes(b) } }\n')
pair('a choice inside of a helper',two(U+'let o = f(a1, b1); '+see('o','ar','x')+'unit'),
 'fn f(a: Own, b: Own) -> Own { close(b); a }\n','fn f(a: Own, b: Own) -> Own { pick(a, b) }\n')
pair('written before the choice',two(U+'let o = f(a1, b1); let Own { r, a: al, d } = o; let v = loan_read(d) { |s| let q = ref_from_ptr(read, r, s); read(q@k) }; close(Own { r: r, a: al, d: d }); '+ARR+'unit'),
 'fn f(a: Own, b: Own) -> Own { pick(a, b) }\n','''fn f(a: Own, b: Own) -> Own { let Own { r, a: al, d } = a; loan_read(d) { |s| let q = ref_from_ptr(write, r, s); store(q@k, usize(9)) }; pick(Own { r: r, a: al, d: d }, b) }\n''')
pair('another name of the same root',two(U+'close(b1); let o = f(a1, ar); '+see('o','ar','x')+ARR+'unit'),
 'fn f(o: Own, p: ptr<N>) -> Own { o }\n','fn f(o: Own, p: ptr<N>) -> Own { let Own { r, a, d } = o; loan_read(d) { |s| let q = ref_from_ptr(write, r, s); store(q@k, usize(9)) }; Own { r: r, a: a, d: d } }\n')
# link in what comes back
lk=f'''fn main() -> unit {{ let a = match try_allocate_one<N>() {{ None => {{ return unit; }}, Some(g) => {{ fill(g, usize(1), {O}::None) }}, }}; let Own {{ r: ar, a: aa, d }} = a;
 let g = match try_allocate_one<N>() {{ None => {{ close(Own {{ r: ar, a: aa, d: d }}); return unit; }}, Some(g) => {{ g }}, }};
 let m = loan_read(d) {{ |s| f(g, ar, s) }}; let Part {{ r: b, a: allocation }} = m;
 TAIL }}
'''
e2='let e1 = loan_exclusive_read(d) { |x| destroy(b, x) }; deallocate(allocation, erase_slot<N>(e1)); let e2 = loan_exclusive_read(d) { |x| destroy(ar, x) }; deallocate(aa, erase_slot<N>(e2)); finalize_domain(d)'
e1='let e2 = loan_exclusive_read(d) { |x| destroy(ar, x) }; deallocate(aa, erase_slot<N>(e2)); let v = loan_read(d) { |s| let q = ref_from_ptr(read, b, s); match read(q@next) { None => { usize(0) }, Some(p) => { let z = ref_from_ptr(read, p, s); read(z@k) }, } }; let e1 = loan_exclusive_read(d) { |x| destroy(b, x) }; deallocate(allocation, erase_slot<N>(e1)); finalize_domain(d)'
mk=lambda n:f'fn f(g: OneBacking, p: ptr<N>, s: ref<read,LifetimeDomain>) -> Part {{ let OneBacking {{ allocation, raw }} = g; let t = into_slot<N>(raw); let r = initialize(t, N {{ k: usize(2), next: {n} }}, s); Part {{ r: r, a: allocation }} }}\n'
pair('a new root that points back',lk.replace('TAIL',e1),mk(O+'::None'),mk(O+'::Some(p)'))
# a Domain that comes back with one more root under it
ld=f'''struct Pair {{ r: ptr<N>, a: Allocation, d: LifetimeDomain, more: bool }}
fn main() -> unit {{ let d = lifetime_domain(); let g = match try_allocate_one<N>() {{ None => {{ finalize_domain(d); return unit; }}, Some(g) => {{ g }}, }}; let o = f(g, d); let Own {{ r, a, d: d2 }} = o; TAIL }}
'''
dm=f'let OneBacking {{ allocation, raw }} = g; let t = into_slot<N>(raw); '
pair('whose Domain governs the new root',ld.replace('let d = lifetime_domain(); let g','let d = lifetime_domain(); let g').replace('TAIL','close(Own { r: r, a: a, d: d2 })'),
 f'fn f(g: OneBacking, d: LifetimeDomain) -> Own {{ {dm}let r = loan_read(d) {{ |s| initialize(t, N {{ k: usize(1), next: {O}::None }}, s) }}; Own {{ r: r, a: allocation, d: d }} }}\n',
 f'fn f(g: OneBacking, d: LifetimeDomain) -> Own {{ {dm}let n = lifetime_domain(); let r = loan_read(d) {{ |s| initialize(t, N {{ k: usize(1), next: {O}::None }}, s) }}; Own {{ r: r, a: allocation, d: n }} }}\n')
# a helper that closes the Domain while the caller has one more root there
cl=f"""fn main() -> unit {{ let a = match try_allocate_one<N>() {{ None => {{ return unit; }}, Some(g) => {{ fill(g, usize(1), {O}::None) }}, }}; let Own {{ r, a: al, d }} = a;
 let g = match try_allocate_one<N>() {{ None => {{ close(Own {{ r: r, a: al, d: d }}); return unit; }}, Some(g) => {{ g }}, }};
 let OneBacking {{ allocation, raw }} = g; let t = into_slot<N>(raw); let b = loan_read(d) {{ |s| initialize(t, N {{ k: usize(3), next: {O}::None }}, s) }};
 let d2 = f(r, al, d); let e = loan_exclusive_read(d2) {{ |x| destroy(b, x) }}; deallocate(allocation, erase_slot<N>(e)); finalize_domain(d2) }}
"""
h='let e = loan_exclusive_read(d) { |x| destroy(r, x) }; deallocate(a, erase_slot<N>(e)); '
pair('a Domain that still governs a root of the caller',cl,'fn f(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> LifetimeDomain { '+h+'d }\n','fn f(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> LifetimeDomain { '+h+'finalize_domain(d); lifetime_domain() }\n')
if __name__=='__main__':
    os.makedirs('/tmp/more',exist_ok=True)
    for i,(n,k,s) in enumerate(A):
        f=f'/tmp/more/{i}.nl'; open(f,'w').write(s); o=[]
        for v in sys.argv[1:]:
            p=subprocess.run([v,'--check',f],capture_output=True,text=True); m=re.search(r'(\d+:\d+)\S* error\S*\[([A-Z0-9-]+)\]: ?(.*)',p.stderr); o.append('accepted' if not p.returncode else m and ' '.join(m.groups())[:120])
        print(i,k,n,'|',' | '.join(map(str,o)))
