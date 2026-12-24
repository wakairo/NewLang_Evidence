fn low(x: u32) -> u32 { x % u32(65536) }
fn main() -> unit { let y = low(u32(65537)); assert(y == u32(1)); unit }
