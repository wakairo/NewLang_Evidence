struct P { a: u16, b: u16 }
fn f(p: P) -> u16 { if (p@a < u16(9)) { p@a + u16(1) } else { u16(4) } }
fn main() -> unit { let q = f(P { a: u16(3), b: u16(3) }); assert(q == u16(4)); unit }
