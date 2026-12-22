struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: P, b: u8 }
sum S { N, Y(P) }
sum K { A, B }
fn h(q: ref<write,P>, c: bool, k: K) -> P { match k { A => { store(q, P { v: u8(5), n: u8(6) }); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,P>, c: bool, k: K) -> P { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = S::Y(P { v: u8(1), n: u8(2) }); let got = loan_write(x) { |held| match held { N => { P { v: u8(1), n: u8(2) } }, Y(r) => { hh(r, c, k) }, } }; let after = match x { N => { P { v: u8(1), n: u8(2) } }, Y(z) => { z }, }; assert(got@v == u8(5)); assert(got@n == u8(6)); assert(after@v == u8(5)); assert(after@n == u8(6)); unit }
fn main() -> unit { run(true, K::A) }
