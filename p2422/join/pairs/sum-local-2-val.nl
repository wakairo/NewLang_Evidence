sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K) -> u8 { let q = S::V(u8(1)); match s { A => { loan_write(q) { |t| store(t, S::V(u8(5))) }; unit }, B => { loan_write(q) { |t| store(t, S::N) }; unit }, }; match q { N => { u8(0) }, V(p) => { p } } }
fn main() -> unit {
   let a0 = run(true, false, K::A); assert(a0 == u8(5));
   let a1 = run(false, true, K::B); assert(a1 == u8(0));
  unit
}
