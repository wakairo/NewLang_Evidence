"""How much ordinary code may follow or repeat a run-time link choice before CHECK gives up."""
import os,sys
out=sys.argv[1]
T='ptr<N>'
HEAD='''struct N { v: u16, next: Option<ptr<N>> }
fn set(a: ptr<N>, k: Option<ptr<N>>, s: ref<read,LifetimeDomain>) -> unit { let x = ref_from_ptr(write, a, s); store(x@next, k) }
fn nextv(a: ptr<N>, s: ref<read,LifetimeDomain>) -> u16 { let x = ref_from_ptr(read, a, s); match read(x@next) { None => { u16(0) }, Some(t) => { let r = ref_from_ptr(read, t, s); read(r@v) }, } }
fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, } }
fn work(n: usize) -> usize { if (n < usize(10)) { n + usize(1) } else { usize(0) } }
'''
def prog(params, args, body, stale=False):
    """Two nodes p and q; body runs while both are live. stale leaves p.next -> q when q ends."""
    clear='' if stale else '   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };\n'
    return HEAD+f'''fn run({params}) -> unit {{
 match try_allocate_one<N>() {{ None => {{ unit }}, Some(g1) => {{
  let OneBacking {{ allocation, raw }} = g1; let ap = allocation; let sp = into_slot<N>(raw); let d = lifetime_domain();
  let p = loan_read(d) {{ |z| initialize(sp, N {{ v: u16(1), next: Option<ptr<N>>::None }}, z) }};
  match try_allocate_one<N>() {{ None => {{ unit }}, Some(g2) => {{
   let OneBacking {{ allocation, raw }} = g2; let aq = allocation; let sq = into_slot<N>(raw);
   let q = loan_read(d) {{ |z| initialize(sq, N {{ v: u16(2), next: Option<ptr<N>>::None }}, z) }};
{body}{clear}   let eq = loan_exclusive_read(d) {{ |z| destroy(q, z) }}; deallocate(aq, erase_slot<N>(eq)); unit }}, }};
  let last = loan_read(d) {{ |z| nextv(p, z) }}; assert(last == u16(0));
  let ep = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }}, }}
}}
fn main() -> unit {{ {args} unit }}
'''
def w(n,s): open(os.path.join(out,n+'.nl'),'w').write(s)
Q='Option<ptr<N>>::Some(q)'; NO='Option<ptr<N>>::None'
link=lambda c:f'   if ({c}) {{ loan_read(d) {{ |z| set(p, {Q}, z) }} }} else {{ unit }};\n'
clr=f'   loan_read(d) {{ |z| set(p, {NO}, z) }};\n'
see=lambda i:f'   let o{i} = loan_read(d) {{ |z| nextv(p, z) }};\n'
one='run(coin());'
for k in (1,2,3,4,5,6,8):
    # the same choice made k times, each undone before the next one
    w(f'undone_{k}_ok',prog('c: bool',one,''.join(link('c')+see(i)+clr for i in range(k))))
    # k different conditions, each undone
    ps=', '.join(f'c{i}: bool' for i in range(k)); a='run('+', '.join(['coin()']*k)+');'
    w(f'conds_{k}_ok',prog(ps,a,''.join(link(f'c{i}')+see(i)+clr for i in range(k))))
    w(f'conds_{k}_stale_BAD',prog(ps,a,''.join(link(f'c{i}')+see(i) for i in range(k)),stale=True))
for k in (1,2,4,8,12,16,24,32):
    # one choice, then k unrelated statements
    w(f'then_calls_{k}_ok',prog('c: bool, n: usize','run(coin(), usize(3));',link('c')+''.join(f'   let w{i} = work(n);\n' for i in range(k))+see(0)))
    w(f'then_ifs_{k}_ok',prog('c: bool, n: usize','run(coin(), usize(3));',link('c')+''.join(f'   let w{i} = if (n < usize({i+1})) {{ usize(1) }} else {{ usize(2) }};\n' for i in range(k))+see(0)))
    w(f'then_allocs_{k}_ok',prog('c: bool, n: usize','run(coin(), usize(3));',link('c')+''.join(f'   let w{i} = coin();\n' for i in range(k))+see(0)))
    w(f'then_calls_{k}_stale_BAD',prog('c: bool, n: usize','run(coin(), usize(3));',link('c')+''.join(f'   let w{i} = work(n);\n' for i in range(k))+see(0),stale=True))
# whole operation repeated by calls
for k in (1,2,4,6,8,12,16):
    w(f'reruns_{k}_ok',prog('c: bool','run(coin()); '*k,link('c')+see(0)))
