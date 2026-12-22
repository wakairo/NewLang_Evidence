struct P { v: u8, n: u8 }
sum L { E, F(u8) }
struct W { a: bool, b: u8 }
sum S { N, Y(bool) }
sum K { A, B }
fn run(c: bool, k: K) -> unit { let x = false; let got = loan_write(x) { |r| match k { A => { store(r, true); unit }, B => { unit }, }; read(r) }; let e_got = if (got) { u8(1) } else { u8(0) }; assert(e_got == u8(1));  let e_x = if (x) { u8(1) } else { u8(0) }; assert(e_x == u8(1));  unit }
fn main() -> unit { run(true, K::A) }
