fn f(extern: u8) -> u8 { extern }
fn main() -> unit { let extern = u8(3); let x = f(extern); assert(x == u8(3)) }
