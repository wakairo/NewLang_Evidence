fn f(x: u8) -> u8 { if (x < u8(9)) { x + u8(1) } else { u8(9) + u8(1) } }
fn main() -> unit { let q1 = f(u8(3)); assert(q1 == u8(4)); let q2 = f(u8(200)); assert(q2 == u8(10)); unit }
