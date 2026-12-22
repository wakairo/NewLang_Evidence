struct S { a: u8, b: u8 }
fn f(c: bool) -> u8 { let s = S { a: u8(1), b: u8(2) }; let u = if (c) { let p = loan_write(s@a) { |r| store(r, u8(3)) }; let q = loan_write(s@b) { |r| store(r, u8(4)) }; unit } else { unit }; s@a + s@b }
fn main() -> unit { let z = f(u8(1) < u8(2)); assert(z == u8(7)); unit }
