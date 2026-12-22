struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u16, b: u8 }
sum S { N, Y(u16) }
sum K { A, B }
fn run(c: bool, k: K) -> unit { let x = S::Y(u16(300)); let got = loan_write(x) { |held| match held { N => { u16(300) }, Y(r) => { match k { A => { store(r, u16(5)); unit }, B => { unit }, }; read(r) }, } }; let after = match x { N => { u16(300) }, Y(z) => { z }, }; assert(got == u16(5)); assert(after == u16(5)); unit }
fn main() -> unit { run(true, K::A) }
