fn f(b: byte) -> u8 { u8(b) }
fn g(x: u8) -> byte { byte(x) }
fn main() -> unit { let y = f(g(u8(200))); assert(y == u8(200)); }
