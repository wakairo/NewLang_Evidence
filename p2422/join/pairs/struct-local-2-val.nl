sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K) -> u8 { let q = P { v: u8(1), n: u8(2) }; match s { A => { loan_write(q) { |t| store(t, P { v: u8(5), n: u8(6) }) }; unit }, B => { loan_write(q@n) { |t| store(t, u8(9)) }; unit }, }; if (q@v == u8(5)) { q@n } else { if (q@n == u8(9)) { u8(9) } else { u8(3) } } }
fn main() -> unit {
   let a0 = run(true, false, K::A); assert(a0 == u8(6));
   let a1 = run(false, true, K::B); assert(a1 == u8(9));
  unit
}
