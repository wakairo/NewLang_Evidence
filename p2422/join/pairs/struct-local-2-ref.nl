sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, r: ref<read,K>) -> u8 { let q = P { v: u8(1), n: u8(2) }; match r { A => { loan_write(q) { |t| store(t, P { v: u8(5), n: u8(6) }) }; unit }, B => { loan_write(q@n) { |t| store(t, u8(9)) }; unit }, }; if (q@v == u8(5)) { q@n } else { if (q@n == u8(9)) { u8(9) } else { u8(3) } } }
fn main() -> unit {
   let s0 = K::A; let a0 = loan_read(s0) { |r| run(true, false, r) }; assert(a0 == u8(6));
   let s1 = K::B; let a1 = loan_read(s1) { |r| run(false, true, r) }; assert(a1 == u8(9));
  unit
}
