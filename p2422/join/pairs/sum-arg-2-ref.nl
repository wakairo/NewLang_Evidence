sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(w: ref<write,S>, c: bool, d: bool, r: ref<read,K>) -> u8 { match r { A => { store(w, S::V(u8(5))); unit }, B => { store(w, S::N); unit }, }; match w { N => { u8(0) }, V(p) => { read(p) } } }
fn main() -> unit {
  let x0 = S::V(u8(1)); let s0 = K::A; let a0 = loan_write(x0) { |w0| loan_read(s0) { |r| run(w0, true, false, r) } }; assert(a0 == u8(5)); let q0 = match x0 { N => { u8(0) }, V(p) => { p } }; assert(q0 == u8(5));
  let x1 = S::V(u8(1)); let s1 = K::B; let a1 = loan_write(x1) { |w0| loan_read(s1) { |r| run(w0, false, true, r) } }; assert(a1 == u8(0)); let q1 = match x1 { N => { u8(0) }, V(p) => { p } }; assert(q1 == u8(0));
  unit
}
