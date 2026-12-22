struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: P, b: u8 }
sum S { N, Y(P) }
sum K { A, B }
fn h(q: ref<write,P>, c: bool, k: K) -> P { match k { A => { store(q, P { v: u8(5), n: u8(6) }); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,P>, c: bool, k: K) -> P { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = P { v: u8(1), n: u8(2) }; let got = loan_write(x) { |r| hh(r, c, k) }; assert(got@v == u8(5)); assert(got@n == u8(6)); assert(x@v == u8(5)); assert(x@n == u8(6)); unit }
fn main() -> unit { run(true, K::A) }
