sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, s: K) -> u8 { let y = if (c) { match s { A => { u8(1) }, B => { u8(2) }, } } else { u8(2) }; y }
fn main() -> unit {
   let a0 = run(true, false, K::A); assert(a0 == u8(1));
   let a1 = run(false, true, K::B); assert(a1 == u8(2));
  unit
}
