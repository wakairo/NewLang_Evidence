fn f(x: u16) -> u16 { if (x > u16(2)) { u16(12) / x } else { u16(4) } }
fn main() -> unit { let q = f(u16(3)); assert(q == u16(4)); unit }
