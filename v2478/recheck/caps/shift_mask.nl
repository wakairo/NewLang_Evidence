fn hi(x: u32) -> u32 { (x >> usize(16)) & u32(65535) }
fn main() -> unit { let y = hi(u32(65536)); assert(y == u32(1)); unit }
