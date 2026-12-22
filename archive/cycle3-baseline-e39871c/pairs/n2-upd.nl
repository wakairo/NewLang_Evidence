fn f(x: u8, c: bool) -> u8 { let i = if (x < u8(9)) { x } else { u8(9) }; loan_write(i) { |r| store(r, u8(255)) }; i + u8(1) }
fn main() -> unit {  unit }
