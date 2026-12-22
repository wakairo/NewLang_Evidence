sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(w: ref<write,u8>, c: bool, d: bool, s: K3) -> u8 { let y = match s { A3 => { store(w, u8(5)); u8(1) }, B3 => { u8(2) }, C3 => { store(w, u8(6)); u8(3) }, }; assert(y == u8(1) || y == u8(2) || y == u8(3)); read(w) }
fn main() -> unit {
  let x0 = u8(1); let a0 = loan_write(x0) { |w0| run(w0, true, false, K3::A3) }; assert(a0 == u8(5)); let q0 = x0; assert(q0 == u8(5));
  let x1 = u8(1); let a1 = loan_write(x1) { |w0| run(w0, false, true, K3::B3) }; assert(a1 == u8(1)); let q1 = x1; assert(q1 == u8(1));
  let x2 = u8(1); let a2 = loan_write(x2) { |w0| run(w0, false, false, K3::C3) }; assert(a2 == u8(6)); let q2 = x2; assert(q2 == u8(6));
  unit
}
