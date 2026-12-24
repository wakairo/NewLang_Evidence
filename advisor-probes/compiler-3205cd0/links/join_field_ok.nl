struct N { v: u16, next: Option<ptr<N>>, prev: Option<ptr<N>> }

fn pickc() -> bool { match try_allocate_one<u8>() { None => { false }, Some(c0) => { let OneBacking { allocation, raw } = c0; deallocate(allocation, raw); true }, } }
fn run(c: bool, n: usize) -> unit {
 match try_allocate_one<N>() { None => { unit }, Some(g1) => {
  let OneBacking { allocation, raw } = g1; let ap = allocation; let sp = into_slot<N>(raw); let d = lifetime_domain();
  let p = loan_read(d) { |z| initialize(sp, N { v: u16(1), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }, z) };
  match try_allocate_one<N>() { None => { unit }, Some(g2) => {
   let OneBacking { allocation, raw } = g2; let aq = allocation; let sq = into_slot<N>(raw);
   let q = loan_read(d) { |z| initialize(sq, N { v: u16(2), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }, z) };
   loan_read(d) { |z| let r = ref_from_ptr(write, p, z); store(r@next, Option<ptr<N>>::Some(q)) }; loan_read(d) { |z| let r = ref_from_ptr(write, q, z); store(r@next, Option<ptr<N>>::Some(p)) }; let k = if (c) { loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r@next) } } else { loan_read(d) { |z| let r = ref_from_ptr(read, q, z); read(r@next) } };let o = loan_read(d) { |z| match k { None => { u16(0) }, Some(t) => { let r = ref_from_ptr(read, t, z); read(r@v) }, } };
   let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; deallocate(aq, erase_slot<N>(eq)); unit }, };
  
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }, }
}
fn main() -> unit { run(true, usize(3)); run(false, usize(0)); unit }
