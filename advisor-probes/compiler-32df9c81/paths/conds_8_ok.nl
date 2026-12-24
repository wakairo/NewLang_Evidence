struct N { v: u16, next: Option<ptr<N>> }
fn set(a: ptr<N>, k: Option<ptr<N>>, s: ref<read,LifetimeDomain>) -> unit { let x = ref_from_ptr(write, a, s); store(x@next, k) }
fn nextv(a: ptr<N>, s: ref<read,LifetimeDomain>) -> u16 { let x = ref_from_ptr(read, a, s); match read(x@next) { None => { u16(0) }, Some(t) => { let r = ref_from_ptr(read, t, s); read(r@v) }, } }
fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, } }
fn work(n: usize) -> usize { if (n < usize(10)) { n + usize(1) } else { usize(0) } }
fn run(c0: bool, c1: bool, c2: bool, c3: bool, c4: bool, c5: bool, c6: bool, c7: bool) -> unit {
 match try_allocate_one<N>() { None => { unit }, Some(g1) => {
  let OneBacking { allocation, raw } = g1; let ap = allocation; let sp = into_slot<N>(raw); let d = lifetime_domain();
  let p = loan_read(d) { |z| initialize(sp, N { v: u16(1), next: Option<ptr<N>>::None }, z) };
  match try_allocate_one<N>() { None => { unit }, Some(g2) => {
   let OneBacking { allocation, raw } = g2; let aq = allocation; let sq = into_slot<N>(raw);
   let q = loan_read(d) { |z| initialize(sq, N { v: u16(2), next: Option<ptr<N>>::None }, z) };
   if (c0) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let o0 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   if (c1) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let o1 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   if (c2) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let o2 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   if (c3) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let o3 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   if (c4) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let o4 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   if (c5) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let o5 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   if (c6) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let o6 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   if (c7) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let o7 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; deallocate(aq, erase_slot<N>(eq)); unit }, };
  let last = loan_read(d) { |z| nextv(p, z) }; assert(last == u16(0));
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }, }
}
fn main() -> unit { run(coin(), coin(), coin(), coin(), coin(), coin(), coin(), coin()); unit }
