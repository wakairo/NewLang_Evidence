sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K) -> u8 { loop (i = u8(0)) { if (i < u8(3)) { let y = match s { A => { return u8(9); }, B => { unit }, }; continue(i + u8(1)); } else { break i; } } }
fn main() -> unit {
   let a0 = run(true, false, K::A); assert(a0 == u8(9));
   let a1 = run(false, true, K::B); assert(a1 == u8(3));
  unit
}
