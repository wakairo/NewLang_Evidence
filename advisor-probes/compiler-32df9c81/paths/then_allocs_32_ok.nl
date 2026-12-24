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
   let w0 = coin();
   let w1 = coin();
   let w2 = coin();
   let w3 = coin();
   let w4 = coin();
   let w5 = coin();
   let w6 = coin();
   let w7 = coin();
   let w8 = coin();
   let w9 = coin();
   let w10 = coin();
   let w11 = coin();
   let w12 = coin();
   let w13 = coin();
   let w14 = coin();
   let w15 = coin();
   let w16 = coin();
   let w17 = coin();
   let w18 = coin();
   let w19 = coin();
   let w20 = coin();
   let w21 = coin();
   let w22 = coin();
   let w23 = coin();
   let w24 = coin();
   let w25 = coin();
   let w26 = coin();
   let w27 = coin();
   let w28 = coin();
   let w29 = coin();
   let w30 = coin();
   let w31 = coin();
   let o0 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; deallocate(aq, erase_slot<N>(eq)); unit }, };
  let last = loan_read(d) { |z| nextv(p, z) }; assert(last == u16(0));
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }, }
}
fn main() -> unit { run(coin(), usize(3)); unit }
