sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, r: ref<read,K>) -> u8 { let q = S::V(u8(1)); match r { A => { loan_write(q) { |t| store(t, S::V(u8(5))) }; unit }, B => { loan_write(q) { |t| store(t, S::N) }; unit }, }; match q { N => { u8(0) }, V(p) => { p } } }
fn main() -> unit {
   let s0 = K::A; let a0 = loan_read(s0) { |r| run(true, false, r) }; assert(a0 == u8(5));
   let s1 = K::B; let a1 = loan_read(s1) { |r| run(false, true, r) }; assert(a1 == u8(0));
  unit
}
