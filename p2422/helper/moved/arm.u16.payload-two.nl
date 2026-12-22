struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u16, b: u8 }
sum S { N, Y(u16) }
sum K { A, B }
fn h(q: ref<write,u16>, c: bool, k: K) -> u16 { match k { A => { store(q, u16(5)); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,u16>, c: bool, k: K) -> u16 { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = S::Y(u16(300)); let got = loan_write(x) { |held| match held { N => { u16(300) }, Y(r) => { hh(r, c, k) }, } }; let after = match x { N => { u16(300) }, Y(z) => { z }, }; assert(got == u16(5)); assert(after == u16(5)); unit }
fn main() -> unit { run(true, K::A) }
