fn has(f: u32) -> u32 { f & u32(4) }
fn main() -> unit { let y = has(u32(6)); assert(y == u32(4)); unit }
