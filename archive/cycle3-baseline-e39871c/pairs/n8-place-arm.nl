fn f(x: u8, y: u8, c: bool) -> u8 { let i = if (x < u8(9)) { x } else { u8(9) }; if (c) { loan_write(i) { |r| store(r, y) } } else { unit }; i + u8(1) }
fn main() -> unit {  unit }
