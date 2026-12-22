fn g(x: u8) -> u8 { if (x < u8(9)) { x } else { u8(9) } }
fn f(x: u8) -> u8 { let v = u8(1); if (x < u8(2)) { loan_write(v) { |r| store(r, u8(2)) } } else { unit }; let z = if (x < u8(9)) { x + u8(3) } else { u8(6) }; z }
fn main() -> unit { let r = f(u8(3)); assert(r == u8(6)); unit }
