struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u16, b: u8 }
sum S { N, Y(u16) }
sum K { A, B }
fn run(c: bool, k: K) -> unit { let x = u16(300); let got = loan_write(x) { |r| match k { A => { store(r, u16(5)); unit }, B => { unit }, }; read(r) }; assert(got == u16(5)); assert(x == u16(5)); unit }
fn main() -> unit { run(true, K::A) }
