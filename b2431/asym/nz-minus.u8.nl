fn f(x: u8) -> u8 { if (x > u8(2) && x < u8(9)) { let d = x - u8(2); u8(4) / d } else { u8(4) } }
fn main() -> unit { let q = f(u8(3)); assert(q == u8(4)); unit }
