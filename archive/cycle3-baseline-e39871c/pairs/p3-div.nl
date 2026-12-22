fn f(x: u8) -> u8 { let i = if (x < u8(9)) { u8(1) } else { u8(9) }; u8(9) / i }
fn main() -> unit { let q1 = f(u8(1)); assert(q1 == u8(9)); unit }
