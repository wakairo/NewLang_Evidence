fn f(type: u8) -> u8 { type }
fn main() -> unit { let type = u8(3); let x = f(type); assert(x == u8(3)) }
