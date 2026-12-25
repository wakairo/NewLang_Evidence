fn valid(c: u32) -> bool { c < u32(4294967294) }
fn main() -> unit { let v = valid(u32(128512)); assert(v); unit }
