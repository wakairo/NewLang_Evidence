sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K3) -> u8 { loop (i = u8(0)) { if (i < u8(3)) { let q = u8(1); match s { A3 => { loan_write(q) { |t| store(t, u8(5)) }; unit }, B3 => { unit }, C3 => { unit }, }; if (q == u8(5)) { break q; } else { continue(i + u8(1)); } } else { break i; } } }
fn main() -> unit {
   let a0 = run(true, false, K3::A3); assert(a0 == u8(5));
   let a1 = run(false, true, K3::B3); assert(a1 == u8(3));
   let a2 = run(false, false, K3::C3); assert(a2 == u8(3));
  unit
}
