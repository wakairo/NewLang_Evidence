struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u8, b: u8 }
sum S { N, Y(u8) }
sum K { A, B }
fn h(q: ref<write,u8>) -> u8 { store(q, u8(5)); read(q) }
fn hh(q: ref<write,u8>) -> u8 { h(q) }
fn run(c: bool, k: K) -> unit { let x = W { a: u8(1), b: u8(3) }; let got = loan_write(x) { |held| hh(held@a) }; assert(x@b == u8(3)); let after = x@a; assert(got == u8(5)); assert(after == u8(5)); unit }
fn main() -> unit { run(true, K::A) }
