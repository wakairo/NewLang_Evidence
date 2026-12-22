struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: P, b: u8 }
sum S { N, Y(P) }
sum K { A, B }
fn run(c: bool, k: K) -> unit { let x = W { a: P { v: u8(1), n: u8(2) }, b: u8(3) }; let got = loan_write(x) { |held| match k { A => { store(held@a, P { v: u8(5), n: u8(6) }); unit }, B => { unit }, }; read(held@a) }; assert(x@b == u8(3)); let after = x@a; assert(got@v == u8(5)); assert(got@n == u8(6)); assert(after@v == u8(5)); assert(after@n == u8(6)); unit }
fn main() -> unit { run(true, K::A) }
