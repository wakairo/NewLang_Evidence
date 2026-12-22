sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K) -> u8 { let q = u8(1); match s { A => { loan_write(q) { |t| store(t, u8(5)) }; unit }, B => { unit }, }; q }
fn main() -> unit {
   let a0 = run(true, false, K::A); assert(a0 == u8(5));
   let a1 = run(false, true, K::B); assert(a1 == u8(1));
  unit
}
