struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: usize, b: u8 }
sum S { N, Y(usize) }
sum K { A, B }
fn h(q: ref<write,usize>, c: bool, k: K) -> usize { match k { A => { store(q, usize(5)); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,usize>, c: bool, k: K) -> usize { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = S::Y(usize(1)); let got = loan_write(x) { |held| match held { N => { usize(1) }, Y(r) => { hh(r, c, k) }, } }; let after = match x { N => { usize(1) }, Y(z) => { z }, }; assert(got == usize(5)); assert(after == usize(5)); unit }
fn main() -> unit { run(true, K::A) }
