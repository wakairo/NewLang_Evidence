sum K { A, B }
struct P { v: u8, n: u8 }
sum L { E, F(u8) }
fn f(s: K) -> u8 { let q = L::F(u8(5)); match s { A => { loan_write(q) { |t| store(t, L::F(u8(250))) }; unit }, B => { unit }, }; match q { E => { u8(0) }, F(v) => { v + u8(10) } } }
fn pick(c: u8) -> K { if (c == u8(1)) { K::A } else { K::B } }
fn main() -> unit { let a = f(pick(u8(1))); unit }
