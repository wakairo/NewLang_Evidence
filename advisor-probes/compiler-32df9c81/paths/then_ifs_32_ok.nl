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
   let w0 = if (n < usize(1)) { usize(1) } else { usize(2) };
   let w1 = if (n < usize(2)) { usize(1) } else { usize(2) };
   let w2 = if (n < usize(3)) { usize(1) } else { usize(2) };
   let w3 = if (n < usize(4)) { usize(1) } else { usize(2) };
   let w4 = if (n < usize(5)) { usize(1) } else { usize(2) };
   let w5 = if (n < usize(6)) { usize(1) } else { usize(2) };
   let w6 = if (n < usize(7)) { usize(1) } else { usize(2) };
   let w7 = if (n < usize(8)) { usize(1) } else { usize(2) };
   let w8 = if (n < usize(9)) { usize(1) } else { usize(2) };
   let w9 = if (n < usize(10)) { usize(1) } else { usize(2) };
   let w10 = if (n < usize(11)) { usize(1) } else { usize(2) };
   let w11 = if (n < usize(12)) { usize(1) } else { usize(2) };
   let w12 = if (n < usize(13)) { usize(1) } else { usize(2) };
   let w13 = if (n < usize(14)) { usize(1) } else { usize(2) };
   let w14 = if (n < usize(15)) { usize(1) } else { usize(2) };
   let w15 = if (n < usize(16)) { usize(1) } else { usize(2) };
   let w16 = if (n < usize(17)) { usize(1) } else { usize(2) };
   let w17 = if (n < usize(18)) { usize(1) } else { usize(2) };
   let w18 = if (n < usize(19)) { usize(1) } else { usize(2) };
   let w19 = if (n < usize(20)) { usize(1) } else { usize(2) };
   let w20 = if (n < usize(21)) { usize(1) } else { usize(2) };
   let w21 = if (n < usize(22)) { usize(1) } else { usize(2) };
   let w22 = if (n < usize(23)) { usize(1) } else { usize(2) };
   let w23 = if (n < usize(24)) { usize(1) } else { usize(2) };
   let w24 = if (n < usize(25)) { usize(1) } else { usize(2) };
   let w25 = if (n < usize(26)) { usize(1) } else { usize(2) };
   let w26 = if (n < usize(27)) { usize(1) } else { usize(2) };
   let w27 = if (n < usize(28)) { usize(1) } else { usize(2) };
   let w28 = if (n < usize(29)) { usize(1) } else { usize(2) };
   let w29 = if (n < usize(30)) { usize(1) } else { usize(2) };
   let w30 = if (n < usize(31)) { usize(1) } else { usize(2) };
   let w31 = if (n < usize(32)) { usize(1) } else { usize(2) };
   let o0 = loan_read(d) { |z| nextv(p, z) };
   loan_read(d) { |z| set(p, Option<ptr<N>>::None, z) };
   let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; deallocate(aq, erase_slot<N>(eq)); unit }, };
  let last = loan_read(d) { |z| nextv(p, z) }; assert(last == u16(0));
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d); unit }, }
}
fn main() -> unit { run(coin(), usize(3)); unit }
