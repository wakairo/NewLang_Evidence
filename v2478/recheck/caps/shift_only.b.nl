fn hi(x: u32) -> u32 { let n = usize(16); let y = x >> n; y }
fn main() -> unit { let y = hi(u32(65536)); assert(y == u32(1)); unit }
