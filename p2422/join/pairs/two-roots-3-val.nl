sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(w: ref<write,u8>, v: ref<write,u8>, c: bool, d: bool, s: K3) -> u8 { match s { A3 => { store(w, u8(5)); unit }, B3 => { store(v, u8(6)); unit }, C3 => { unit }, }; if (read(v) == u8(6)) { u8(7) } else { read(w) } }
fn main() -> unit {
  let x0 = u8(1); let z0 = u8(2); let a0 = loan_write(z0) { |w1| loan_write(x0) { |w0| run(w0, w1, true, false, K3::A3) } }; assert(a0 == u8(5)); let q0 = x0; assert(q0 == u8(5));
  let x1 = u8(1); let z1 = u8(2); let a1 = loan_write(z1) { |w1| loan_write(x1) { |w0| run(w0, w1, false, true, K3::B3) } }; assert(a1 == u8(7)); let q1 = x1; assert(q1 == u8(1));
  let x2 = u8(1); let z2 = u8(2); let a2 = loan_write(z2) { |w1| loan_write(x2) { |w0| run(w0, w1, false, false, K3::C3) } }; assert(a2 == u8(1)); let q2 = x2; assert(q2 == u8(1));
  unit
}
