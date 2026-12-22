fn f(x: u8) -> u8 { let q = x / u8(10); q + u8(1) }
fn main() -> unit { let z = f(u8(255)); assert(z == u8(26)); unit }
