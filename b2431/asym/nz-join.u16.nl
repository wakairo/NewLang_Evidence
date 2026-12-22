fn f(x: u16) -> u16 { let d = if (x == u16(0)) { u16(1) } else { x }; u16(12) / d }
fn main() -> unit { let q = f(u16(3)); assert(q == u16(4)); unit }
