fn f(export: u8) -> u8 { export }
fn main() -> unit { let export = u8(3); let x = f(export); assert(x == u8(3)) }
