struct P { v: u8, n: u8 }
sum L { E, F(u8) }
sum K { A, B }
fn h(q: ref<write,L>, c: bool, k: K) -> L { match k { A => { store(q, L::E); unit }, B => { unit }, }; read(q) }
fn hh(q: ref<write,L>, c: bool, k: K) -> L { h(q, c, k) }
fn run(c: bool, k: K) -> unit { let x = L::F(u8(1)); let got = loan_write(x) { |r| hh(r, c, k) }; let e_got = match got { E => { u8(0) }, F(z) => { z }, }; assert(e_got == u8(0));  let e_x = match x { E => { u8(0) }, F(z) => { z }, }; assert(e_x == u8(0));  unit }
fn main() -> unit { run(true, K::A) }
