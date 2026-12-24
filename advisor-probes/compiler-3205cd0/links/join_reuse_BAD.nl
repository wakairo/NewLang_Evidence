struct N { v: u16, next: Option<ptr<N>>, prev: Option<ptr<N>> }

fn pickc() -> bool { match try_allocate_one<u8>() { None => { false }, Some(c0) => { let OneBacking { allocation, raw } = c0; deallocate(allocation, raw); true }, } }
fn run(c: bool, n: usize) -> unit {
 match try_allocate_one<N>() { None => { unit }, Some(g1) => {
  let OneBacking { allocation, raw } = g1; let ap = allocation; let sp = into_slot<N>(raw); let d = lifetime_domain();
  let p = loan_read(d) { |z| initialize(sp, N { v: u16(1), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }, z) };
  match try_allocate_one<N>() { None => { unit }, Some(g2) => {
   let OneBacking { allocation, raw } = g2; let aq = allocation; let sq = into_slot<N>(raw);
   let q = loan_read(d) { |z| initialize(sq, N { v: u16(2), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }, z) };
   let k = if (c) { Option<ptr<N>>::Some(p) } else { Option<ptr<N>>::Some(q) };let eq = loan_exclusive_read(d) { |z| destroy(q, z) };let q2 = loan_read(d) { |z| initialize(eq, N { v: u16(7), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }, z) };let o = loan_read(d) { |z| match k { None => { u16(0) }, Some(t) => { let r = ref_from_ptr(read, t, z); read(r@v) }, } };let e3 = loan_exclusive_read(d) { |z| destroy(q2, z) }; deallocate(aq, erase_slot<N>(e3));
    unit }, };
  
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }, }
}
fn main() -> unit { run(true, usize(3)); run(false, usize(0)); unit }
