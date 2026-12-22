fn f(x: u16) -> u16 { let i = if (x < u16(9)) { u16(1) } else { u16(9) }; u16(9) / i }
fn main() -> unit { let q1 = f(u16(1)); assert(q1 == u16(9)); unit }
