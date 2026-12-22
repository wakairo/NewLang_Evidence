sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(w: ref<write,u8>, c: bool, d: bool, s: K3) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); match s { A3 => { return unit; }, B3 => { unit }, C3 => { return unit; }, } }, } }
fn main() -> unit {
  let x0 = u8(1); loan_write(x0) { |w0| run(w0, true, false, K3::A3) }; let q0 = x0; assert(q0 == u8(1));
  let x1 = u8(1); loan_write(x1) { |w0| run(w0, false, true, K3::B3) }; let q1 = x1; assert(q1 == u8(1));
  let x2 = u8(1); loan_write(x2) { |w0| run(w0, false, false, K3::C3) }; let q2 = x2; assert(q2 == u8(1));
  unit
}
