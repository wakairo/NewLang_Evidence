sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(w: ref<write,u8>, c: bool, d: bool, r: ref<read,K>) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); match r { A => { return unit; }, B => { unit }, } }, } }
fn main() -> unit {
  let x0 = u8(1); let s0 = K::A; loan_write(x0) { |w0| loan_read(s0) { |r| run(w0, true, false, r) } }; let q0 = x0; assert(q0 == u8(1));
  let x1 = u8(1); let s1 = K::B; loan_write(x1) { |w0| loan_read(s1) { |r| run(w0, false, true, r) } }; let q1 = x1; assert(q1 == u8(1));
  unit
}
