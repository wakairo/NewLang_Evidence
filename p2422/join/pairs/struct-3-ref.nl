sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(w: ref<write,P>, c: bool, d: bool, r: ref<read,K3>) -> u8 { match r { A3 => { store(w, P { v: u8(5), n: u8(6) }); unit }, B3 => { unit }, C3 => { unit }, }; let q = read(w); if (q@v == u8(5)) { q@n } else { u8(3) } }
fn main() -> unit {
  let x0 = P { v: u8(1), n: u8(2) }; let s0 = K3::A3; let a0 = loan_write(x0) { |w0| loan_read(s0) { |r| run(w0, true, false, r) } }; assert(a0 == u8(6)); let q0 = x0@n; assert(q0 == u8(6));
  let x1 = P { v: u8(1), n: u8(2) }; let s1 = K3::B3; let a1 = loan_write(x1) { |w0| loan_read(s1) { |r| run(w0, false, true, r) } }; assert(a1 == u8(3)); let q1 = x1@n; assert(q1 == u8(2));
  let x2 = P { v: u8(1), n: u8(2) }; let s2 = K3::C3; let a2 = loan_write(x2) { |w0| loan_read(s2) { |r| run(w0, false, false, r) } }; assert(a2 == u8(3)); let q2 = x2@n; assert(q2 == u8(2));
  unit
}
