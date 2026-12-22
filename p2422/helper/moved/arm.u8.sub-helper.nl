struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u8, b: u8 }
sum S { N, Y(u8) }
sum K { A, B }
fn h(q: ref<write,u8>, c: bool, k: K) -> u8 { match k { A => { store(q, u8(5)); unit }, B => { unit }, }; read(q) }
fn run(c: bool, k: K) -> unit { let x = W { a: u8(1), b: u8(3) }; let got = loan_write(x) { |held| h(held@a, c, k) }; assert(x@b == u8(3)); let after = x@a; assert(got == u8(5)); assert(after == u8(5)); unit }
fn main() -> unit { run(true, K::A) }
