fn f(x: u8) -> u8 { if (x != u8(0)) { if (x > u8(0)) { let a = x - u8(1); a } else { u8(4) } } else { u8(4) } }
fn main() -> unit { let q = f(u8(5)); assert(q == u8(4)); unit }
