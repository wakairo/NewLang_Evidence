struct S { nonnull: u8 }
fn main() -> unit { let s = S { nonnull: u8(3) }; let x = s@nonnull; assert(x == u8(3)) }
