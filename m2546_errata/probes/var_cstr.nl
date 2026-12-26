fn f(cstr: u8) -> u8 { cstr }
fn main() -> unit { let cstr = u8(3); let x = f(cstr); assert(x == u8(3)) }
