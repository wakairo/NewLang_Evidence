struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: usize, b: u8 }
sum S { N, Y(usize) }
sum K { A, B }
fn h(q: ref<write,usize>, c: bool, k: K) -> usize { match k { A => { store(q, usize(5)); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,usize>, c: bool, k: K) -> usize { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = usize(1); let got = loan_write(x) { |r| hh(r, c, k) }; assert(got == usize(5)); assert(x == usize(5)); unit }
fn main() -> unit { run(true, K::A) }
