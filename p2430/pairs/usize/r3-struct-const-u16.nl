struct P { a: u16, b: u16 }
fn f(x: u16) -> u16 { let p = P { a: u16(3), b: x }; p@a + u16(1) }
fn main() -> unit { let q0 = f(u16(1)); assert(q0 == u16(4)); unit }
