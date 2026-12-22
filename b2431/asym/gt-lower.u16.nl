fn f(x: u16) -> u16 { if (x != u16(0)) { if (x > u16(0)) { let a = x - u16(1); a } else { u16(4) } } else { u16(4) } }
fn main() -> unit { let q = f(u16(5)); assert(q == u16(4)); unit }
