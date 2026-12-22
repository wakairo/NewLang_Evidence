struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: usize, b: u8 }
sum S { N, Y(usize) }
sum K { A, B }
fn h(q: ref<write,usize>) -> usize { let o = replace(q, usize(5)); store(q, o); read(q) }
fn hh(q: ref<write,usize>) -> usize { h(q) }
fn run(c: bool, k: K) -> unit { let x = usize(1); let got = loan_write(x) { |r| hh(r) }; assert(got == usize(1)); assert(x == usize(1)); unit }
fn main() -> unit { run(true, K::A) }
