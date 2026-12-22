struct P { a: u8, b: u8 }
fn f(x: u8, c: bool) -> u8 { let v = P { a: x, b: x }; if (c) { loan_write(v@b) { |r| store(r, x) }; loan_write(v@b) { |r| store(r, x) } } else { unit }; x }
fn main() -> unit { unit }
