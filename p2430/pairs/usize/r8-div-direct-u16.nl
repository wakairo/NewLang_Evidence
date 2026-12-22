fn f(x: u16) -> u16 { if (x == u16(0)) { u16(9) / u16(1) } else { u16(9) / x } }
fn main() -> unit { let q0 = f(u16(0)); assert(q0 == u16(9)); let q1 = f(u16(3)); assert(q1 == u16(3)); unit }
