fn step(a: u64, x: u8) -> u64 { a + u64(x) }
fn main() -> unit { let r = step(u64(1), u8(2)); assert(r == u64(3)); unit }
