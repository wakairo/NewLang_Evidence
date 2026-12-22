sum K { A, B }
sum K3 { A3, B3, C3 }
sum S { N, V(u8) }
struct P { v: u8, n: u8 }
fn run(w: ref<write,S>, c: bool, d: bool, s: K3) -> u8 { match s { A3 => { store(w, S::V(u8(5))); unit }, B3 => { store(w, S::N); unit }, C3 => { unit }, }; match w { N => { u8(0) }, V(p) => { read(p) } } }
fn main() -> unit {
  let x0 = S::V(u8(1)); let a0 = loan_write(x0) { |w0| run(w0, true, false, K3::A3) }; assert(a0 == u8(5)); let q0 = match x0 { N => { u8(0) }, V(p) => { p } }; assert(q0 == u8(5));
  let x1 = S::V(u8(1)); let a1 = loan_write(x1) { |w0| run(w0, false, true, K3::B3) }; assert(a1 == u8(0)); let q1 = match x1 { N => { u8(0) }, V(p) => { p } }; assert(q1 == u8(0));
  let x2 = S::V(u8(1)); let a2 = loan_write(x2) { |w0| run(w0, false, false, K3::C3) }; assert(a2 == u8(1)); let q2 = match x2 { N => { u8(0) }, V(p) => { p } }; assert(q2 == u8(1));
  unit
}
