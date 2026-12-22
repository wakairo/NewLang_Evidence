struct S { n: u8, t: u8 }
fn f(x: u8, y: u8) -> u8 { let s = S { n: u8(1), t: u8(1) }; let u = if (x < u8(9)) { let k = loan_write(s@n) { |r| store(r, x) }; unit } else { let k = loan_write(s@n) { |r| store(r, y) }; unit }; s@n + u8(1) }
fn main() -> unit { let z = f(u8(3), u8(4)); unit }
