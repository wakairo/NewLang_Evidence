struct P { a: u8, b: u8 }
fn f(p: P) -> u8 { assert(p@a < u8(9)); p@a + u8(1) }
fn main() -> unit { let q = f(P { a: u8(3), b: u8(3) }); assert(q == u8(4)); unit }
