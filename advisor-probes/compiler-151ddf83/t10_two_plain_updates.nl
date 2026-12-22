struct S { a: u8, b: u8 }
fn main() -> unit { let s = S { a: u8(1), b: u8(2) }; let p = loan_write(s@a) { |r| store(r, u8(3)) }; let q = loan_write(s@b) { |r| store(r, u8(4)) }; let t = s@a + s@b; assert(t == u8(7)); unit }
