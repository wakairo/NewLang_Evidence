struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: u8, b: u8 }
sum S { N, Y(u8) }
sum K { A, B }
fn h(q: ref<write,u8>, c: bool, k: K) -> u8 { let o = replace(q, u8(5)); store(q, o); read(q) }
fn hh(q: ref<write,u8>, c: bool, k: K) -> u8 { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = u8(1); let got = loan_write(x) { |r| hh(r, c, k) }; assert(got == u8(1)); assert(x == u8(1)); unit }
fn main() -> unit { run(true, K::A) }
