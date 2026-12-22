sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(c: bool, d: bool, r: ref<read,K3>) -> u8 { let q = P { v: u8(1), n: u8(2) }; match r { A3 => { loan_write(q) { |t| store(t, P { v: u8(5), n: u8(6) }) }; unit }, B3 => { loan_write(q@n) { |t| store(t, u8(9)) }; unit }, C3 => { unit }, }; if (q@v == u8(5)) { q@n } else { if (q@n == u8(9)) { u8(9) } else { u8(3) } } }
fn main() -> unit {
   let s0 = K3::A3; let a0 = loan_read(s0) { |r| run(true, false, r) }; assert(a0 == u8(6));
   let s1 = K3::B3; let a1 = loan_read(s1) { |r| run(false, true, r) }; assert(a1 == u8(9));
   let s2 = K3::C3; let a2 = loan_read(s2) { |r| run(false, false, r) }; assert(a2 == u8(3));
  unit
}
