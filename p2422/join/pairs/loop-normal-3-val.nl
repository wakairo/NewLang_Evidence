sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K3) -> u8 { loop (i = u8(0)) { if (i < u8(3)) { let y = match s { A3 => { u8(1) }, B3 => { u8(2) }, C3 => { u8(3) }, }; let z = i + u8(1); if (y == u8(1)) { break y; } else { continue(z); } } else { break i; } } }
fn main() -> unit {
   let a0 = run(true, false, K3::A3); assert(a0 == u8(1));
   let a1 = run(false, true, K3::B3); assert(a1 == u8(3));
   let a2 = run(false, false, K3::C3); assert(a2 == u8(3));
  unit
}
