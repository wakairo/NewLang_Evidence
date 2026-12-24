struct N { v: u16, next: Option<ptr<N>> }
fn set(a: ptr<N>, k: Option<ptr<N>>, s: ref<read,LifetimeDomain>) -> unit { let x = ref_from_ptr(write, a, s); store(x@next, k) }
fn nextv(a: ptr<N>, s: ref<read,LifetimeDomain>) -> u16 { let x = ref_from_ptr(read, a, s); match read(x@next) { None => { u16(0) }, Some(t) => { let r = ref_from_ptr(read, t, s); read(r@v) }, } }
fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, } }
fn work(n: usize) -> usize { if (n < usize(10)) { n + usize(1) } else { usize(0) } }
fn run(c: bool, n: usize) -> unit {
 match try_allocate_one<N>() { None => { unit }, Some(g1) => {
  let OneBacking { allocation, raw } = g1; let ap = allocation; let sp = into_slot<N>(raw); let d = lifetime_domain();
  let p = loan_read(d) { |z| initialize(sp, N { v: u16(1), next: Option<ptr<N>>::None }, z) };
  match try_allocate_one<N>() { None => { unit }, Some(g2) => {
   let OneBacking { allocation, raw } = g2; let aq = allocation; let sq = into_slot<N>(raw);
   let q = loan_read(d) { |z| initialize(sq, N { v: u16(2), next: Option<ptr<N>>::None }, z) };
   if (c) { loan_read(d) { |z| set(p, Option<ptr<N>>::Some(q), z) } } else { unit };
   let w0 = work(n);
   let w1 = work(n);
   let w2 = work(n);
   let w3 = work(n);
   let w4 = work(n);
   let w5 = work(n);
   let w6 = work(n);
   let w7 = work(n);
   let w8 = work(n);
   let w9 = work(n);
   let w10 = work(n);
   let w11 = work(n);
   let w12 = work(n);
   let w13 = work(n);
   let w14 = work(n);
   let w15 = work(n);
   let w16 = work(n);
   let w17 = work(n);
   let w18 = work(n);
   let w19 = work(n);
   let w20 = work(n);
   let w21 = work(n);
   let w22 = work(n);
   let w23 = work(n);
   let w24 = work(n);
   let w25 = work(n);
   let w26 = work(n);
   let w27 = work(n);
   let w28 = work(n);
   let w29 = work(n);
   let w30 = work(n);
   let w31 = work(n);
   let o0 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; deallocate(aq, erase_slot<N>(eq)); unit }, };
  let last = loan_read(d) { |z| nextv(p, z) }; assert(last == u16(0));
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }, }
}
fn main() -> unit { run(coin(), usize(3)); unit }
