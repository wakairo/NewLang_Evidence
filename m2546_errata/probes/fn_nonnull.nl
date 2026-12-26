fn nonnull(a: u8) -> u8 { a }
fn main() -> unit { let x = nonnull(u8(3)); assert(x == u8(3)) }
