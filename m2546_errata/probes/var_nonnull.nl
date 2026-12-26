fn f(nonnull: u8) -> u8 { nonnull }
fn main() -> unit { let nonnull = u8(3); let x = f(nonnull); assert(x == u8(3)) }
