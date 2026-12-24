struct N { v: u16, next: Option<ptr<N>>, prev: Option<ptr<N>> }
fn link(a: ptr<N>, b: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { let x = ref_from_ptr(write, a, s); let y = ref_from_ptr(write, b, s); store(x@next, Option<ptr<N>>::Some(b)); store(y@prev, Option<ptr<N>>::Some(a)) }
fn unlink(a: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { let x = ref_from_ptr(write, a, s); store(x@next, Option<ptr<N>>::None) }
fn nextv(a: ptr<N>, s: ref<read,LifetimeDomain>) -> u16 { let x = ref_from_ptr(read, a, s); match read(x@next) { None => { u16(0) }, Some(t) => { let r = ref_from_ptr(read, t, s); read(r@v) }, } }
fn nx(a: ptr<N>, s: ref<read,LifetimeDomain>) -> Option<ptr<N>> { let x = ref_from_ptr(read, a, s); read(x@next) }
fn pickc() -> bool { match try_allocate_one<u8>() { None => { false }, Some(c0) => { let OneBacking { allocation, raw } = c0; deallocate(allocation, raw); true }, } }
fn run(c: bool, n: usize) -> unit {
 match try_allocate_one<N>() { None => { unit }, Some(g1) => {
  let OneBacking { allocation, raw } = g1; let ap = allocation; let sp = into_slot<N>(raw); let d = lifetime_domain();
  let p = loan_read(d) { |z| initialize(sp, N { v: u16(1), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }, z) };
  match try_allocate_one<N>() { None => { unit }, Some(g2) => {
   let OneBacking { allocation, raw } = g2; let aq = allocation; let sq = into_slot<N>(raw);
   let q = loan_read(d) { |z| initialize(sq, N { v: u16(2), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }, z) };
   loan_read(d) { |z| link(p, q, z) };let k = loan_read(d) { |z| nx(p, z) };let o = loan_read(d) { |z| match k { None => { u16(0) }, Some(t) => { let r = ref_from_ptr(read, t, z); read(r@v) }, } };assert(o == u16(2)); loan_read(d) { |z| unlink(p, z) };
   let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; deallocate(aq, erase_slot<N>(eq)); unit }, };
  
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }, }
}
fn main() -> unit { run(true, usize(3)); run(false, usize(0)); unit }
