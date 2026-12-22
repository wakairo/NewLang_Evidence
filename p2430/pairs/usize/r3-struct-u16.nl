struct P { a: u16, b: u16 }
fn f(x: u16) -> u16 { if (x < u16(9)) { let p = P { a: x, b: u16(0) }; p@a + u16(1) } else { u16(10) } }
fn main() -> unit { let q1 = f(u16(3)); assert(q1 == u16(4)); let q2 = f(u16(100)); assert(q2 == u16(10)); unit }
