struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: P, b: u8 }
sum S { N, Y(P) }
sum K { A, B }
fn run(c: bool, k: K) -> unit { let x = P { v: u8(1), n: u8(2) }; let got = loan_write(x) { |r| match k { A => { store(r, P { v: u8(5), n: u8(6) }); unit }, B => { unit }, }; read(r) }; assert(got@v == u8(5)); assert(got@n == u8(6)); assert(x@v == u8(5)); assert(x@n == u8(6)); unit }
fn main() -> unit { run(true, K::A) }
