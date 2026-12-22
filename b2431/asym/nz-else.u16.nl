fn f(x: u16) -> u16 { if (x == u16(0)) { u16(4) } else { let a = u16(12) / x; a } }
fn main() -> unit { let q = f(u16(3)); assert(q == u16(4)); unit }
