fn g(x: u8) -> u8 { if (x < u8(9)) { x } else { u8(9) } }
fn f(x: u8) -> u8 { let v = u8(1); let q = if (x < u8(9)) { x } else { return u8(6); }; loan_write(v) { |r| store(r, u8(2)) }; let z = x + u8(3); z }
fn main() -> unit { let r = f(u8(3)); assert(r == u8(6)); unit }
