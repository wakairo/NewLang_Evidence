fn f(x: u16) -> u16 { if (u16(0) < x) { if (x < u16(9)) { let d = x + u16(1); u16(16) / d } else { u16(1) } } else { u16(0) } }
fn main() -> unit { let q0 = f(u16(3)); assert(q0 == u16(4)); unit }
