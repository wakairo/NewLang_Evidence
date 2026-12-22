fn f(x: u16) -> u16 { let i = if (x < u16(9)) { x } else { u16(9) }; assert(i < u16(10)); i + u16(1) }
fn main() -> unit { let q1 = f(u16(3)); assert(q1 == u16(4)); let q2 = f(u16(100)); assert(q2 == u16(10)); unit }
