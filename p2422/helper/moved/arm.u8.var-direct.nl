struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u8, b: u8 }
sum S { N, Y(u8) }
sum K { A, B }
fn run(c: bool, k: K) -> unit { let x = u8(1); let got = loan_write(x) { |r| match k { A => { store(r, u8(5)); unit }, B => { unit }, }; read(r) }; assert(got == u8(5)); assert(x == u8(5)); unit }
fn main() -> unit { run(true, K::A) }
