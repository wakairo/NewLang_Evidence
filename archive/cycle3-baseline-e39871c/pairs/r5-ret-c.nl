fn g() -> u8 { u8(3) }
fn f(x: u8) -> u8 { g() + u8(1) }
fn main() -> unit { let q1 = f(u8(1)); assert(q1 == u8(4)); unit }
