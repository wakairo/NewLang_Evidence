struct P { a: u16, b: u16 }
fn f(x: u16) -> u16 { let p = if (x < u16(9)) { P { a: x, b: u16(0) } } else { P { a: u16(9), b: u16(1) } }; p@a + u16(1) }
fn main() -> unit { let q0 = f(u16(3)); assert(q0 == u16(4)); let q1 = f(u16(8)); assert(q1 == u16(9)); let q2 = f(u16(9)); assert(q2 == u16(10)); let q3 = f(u16(110)); assert(q3 == u16(10)); unit }
