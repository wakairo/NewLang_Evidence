struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: bool, b: u8 }
sum S { N, Y(bool) }
sum K { A, B }
fn h(q: ref<write,bool>, c: bool, k: K) -> bool { match k { A => { store(q, true); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,bool>, c: bool, k: K) -> bool { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = W { a: false, b: u8(3) }; let got = loan_write(x) { |held| hh(held@a, c, k) }; assert(x@b == u8(3)); let after = x@a; let e_got = if (got) { u8(1) } else { u8(0) }; assert(e_got == u8(1));  let e_after = if (after) { u8(1) } else { u8(0) }; assert(e_after == u8(1));  unit }
fn main() -> unit { run(true, K::A) }
