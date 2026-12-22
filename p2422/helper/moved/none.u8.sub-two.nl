struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u8, b: u8 }
sum S { N, Y(u8) }
sum K { A, B }
fn h(q: ref<write,u8>, c: bool, k: K) -> u8 { if (c) { unit } else { store(q, u8(5)) }; read(q) }
fn hh(q: ref<write,u8>, c: bool, k: K) -> u8 { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = W { a: u8(1), b: u8(3) }; let got = loan_write(x) { |held| hh(held@a, c, k) }; assert(x@b == u8(3)); let after = x@a; assert(got == u8(1)); assert(after == u8(1)); unit }
fn main() -> unit { run(true, K::A) }
