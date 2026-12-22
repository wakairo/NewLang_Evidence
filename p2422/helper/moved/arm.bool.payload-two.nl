struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: bool, b: u8 }
sum S { N, Y(bool) }
sum K { A, B }
fn h(q: ref<write,bool>, c: bool, k: K) -> bool { match k { A => { store(q, true); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,bool>, c: bool, k: K) -> bool { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = S::Y(false); let got = loan_write(x) { |held| match held { N => { false }, Y(r) => { hh(r, c, k) }, } }; let after = match x { N => { false }, Y(z) => { z }, }; let e_got = if (got) { u8(1) } else { u8(0) }; assert(e_got == u8(1));  let e_after = if (after) { u8(1) } else { u8(0) }; assert(e_after == u8(1));  unit }
fn main() -> unit { run(true, K::A) }
