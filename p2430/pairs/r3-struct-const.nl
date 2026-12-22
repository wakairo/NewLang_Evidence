struct P { a: u8, b: u8 }
fn f(x: u8) -> u8 { let p = P { a: u8(3), b: x }; p@a + u8(1) }
fn main() -> unit { let q0 = f(u8(1)); assert(q0 == u8(4)); unit }
