fn g() -> u16 { u16(3) }
fn f(x: u16) -> u16 { g() + u16(1) }
fn main() -> unit { let q1 = f(u16(1)); assert(q1 == u16(4)); unit }
