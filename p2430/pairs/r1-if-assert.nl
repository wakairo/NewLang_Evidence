fn f(x: u8) -> u8 { let i = if (x < u8(9)) { x } else { u8(9) }; assert(i < u8(10)); i + u8(1) }
fn main() -> unit { let q1 = f(u8(3)); assert(q1 == u8(4)); let q2 = f(u8(200)); assert(q2 == u8(10)); unit }
