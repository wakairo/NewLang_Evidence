import subprocess,re
import sys; N=sys.argv[1]
S='struct N { o: Option<ptr<N>>, v: u8 }\n'
def prog(fns,body): return S+fns+'''
fn main() -> unit { match try_allocate_one<N>() { None => { unit }, Some(g) => {
 let OneBacking { allocation, raw } = g; let e = into_slot<N>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |s| initialize(e, N { o: Option<ptr<N>>::None, v: u8(1) }, s) };
 '''+body+'''
 let e2 = loan_exclusive_read(d) { |z| destroy(p, z) }; let w = erase_slot<N>(e2); finalize_domain(d); deallocate(allocation, w); unit }, } }
'''
PP='loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@o, Option<ptr<N>>::Some(p)) }; let lo = p; let dead = loan_read(lo) { |r| ptr_from_ref(r) }; let q = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); match r@o { None => { dead }, Some(x) => { ptr_from_ref(x) }, } }; '
GET='fn get(q: ptr<ptr<N>>, s: ref<read,LifetimeDomain>) -> ptr<N> { let r = ref_from_ptr(read, q, s); read(r) }'
GE8='fn get(q: ptr<u8>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, q, s); read(r) }'
SET='loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@o, %s) }; '
CALL='let t = loan_read(d) { |s| get(q, s) };'
PV='let q = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); ptr_from_ref(r@v) }; '
W2='fn w(p: ptr<N>, q: ptr<N>, a: ref<read,LifetimeDomain>, b: ref<read,LifetimeDomain>) -> u8 { let x = ref_from_ptr(write, p, a); let y = ref_from_ptr(write, q, b); store(y@v, u8(1)); store(x@v, u8(200)); %s read(y@v) + u8(250) }'
L='fn peek(p: ptr<u8>) -> u8 { loan_read_ptr(p) { |r| read(r) } }'
LB='let z = u8(4); let zp = loan_read(z) { |r| ptr_from_ref(r) }; let t = peek(zp);'
T=[('中身のptr、変更なし',GET,PP+CALL),('中身のptr、親を別のSomeに替えた後',GET,PP+SET%'Option<ptr<N>>::Some(p)'+CALL),('中身のptr、Noneに替えた後',GET,PP+SET%'Option<ptr<N>>::None'+CALL),
('欄のptr、ほかの欄を替えた後',GE8,PV+SET%'Option<ptr<N>>::None'+CALL),
('中身のptr、関数を通さず替えた後に読む','',PP+SET%'Option<ptr<N>>::None'+'let t = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r) };'),
('同じDomainを2つのrefで渡し、古い値に頼る',W2%'','let t = loan_read(d) { |s| w(p, p, s, s) };'),
('局所のptrを関数で借りる',L,LB),('局所のptrを関数を通さず借りる','','let z = u8(4); let zp = loan_read(z) { |r| ptr_from_ref(r) }; let t = loan_read_ptr(zp) { |r| read(r) };'),
('数の条件を呼ぶ側だけが知る','fn inc(a: u8) -> u8 { a + u8(1) }','let t = inc(u8(3));'),
('添字を呼ぶ側だけが知る','fn at(s: span<read,u8>, i: usize) -> u8 { read(element(s, i)) }','let y = Array<u8,2>{u8(1),u8(2)}; let t = loan_read(y) { |r| at(array_span(r), usize(1)) };'),
('assertで数を引き受ける関数','fn inc(a: u8) -> u8 { assert(a < u8(9)); a + u8(1) }','let t = inc(u8(3));'),
('assertが偽と分かる呼出し','fn inc(a: u8) -> u8 { assert(a < u8(9)); a + u8(1) }','let t = inc(u8(30));')]
for n,f,b in T:
    open('/tmp/x.nl','w').write(prog(f,b)); o=[]
    for a in(['--check'],['--emit-c17-to','/tmp/x.c']):
        r=subprocess.run([N,*a,'/tmp/x.nl'],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\][^\n]*',r.stderr); o.append('通る' if r.returncode==0 else m[0] if m else str(r))
    print('-',n,'：',' / '.join(o))
