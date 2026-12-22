fn f(x: u8) -> u8 { let d = if (x > u8(0)) { x } else { return u8(4); }; u8(12) / d }
fn main() -> unit { let q = f(u8(3)); assert(q == u8(4)); unit }
