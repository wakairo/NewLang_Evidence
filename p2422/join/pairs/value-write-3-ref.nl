sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(w: ref<write,u8>, c: bool, d: bool, r: ref<read,K3>) -> u8 { let y = match r { A3 => { store(w, u8(5)); u8(1) }, B3 => { u8(2) }, C3 => { store(w, u8(6)); u8(3) }, }; assert(y == u8(1) || y == u8(2) || y == u8(3)); read(w) }
fn main() -> unit {
  let x0 = u8(1); let s0 = K3::A3; let a0 = loan_write(x0) { |w0| loan_read(s0) { |r| run(w0, true, false, r) } }; assert(a0 == u8(5)); let q0 = x0; assert(q0 == u8(5));
  let x1 = u8(1); let s1 = K3::B3; let a1 = loan_write(x1) { |w0| loan_read(s1) { |r| run(w0, false, true, r) } }; assert(a1 == u8(1)); let q1 = x1; assert(q1 == u8(1));
  let x2 = u8(1); let s2 = K3::C3; let a2 = loan_write(x2) { |w0| loan_read(s2) { |r| run(w0, false, false, r) } }; assert(a2 == u8(6)); let q2 = x2; assert(q2 == u8(6));
  unit
}
