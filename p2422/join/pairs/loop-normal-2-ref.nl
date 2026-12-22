sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, r: ref<read,K>) -> u8 { loop (i = u8(0)) { if (i < u8(3)) { let y = match r { A => { u8(1) }, B => { u8(2) }, }; let z = i + u8(1); if (y == u8(1)) { break y; } else { continue(z); } } else { break i; } } }
fn main() -> unit {
   let s0 = K::A; let a0 = loan_read(s0) { |r| run(true, false, r) }; assert(a0 == u8(1));
   let s1 = K::B; let a1 = loan_read(s1) { |r| run(false, true, r) }; assert(a1 == u8(3));
  unit
}
