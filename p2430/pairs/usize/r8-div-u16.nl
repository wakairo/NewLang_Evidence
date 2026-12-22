fn f(x: u16) -> u16 { let d = if (x == u16(0)) { u16(1) } else { x }; u16(9) / d }
fn main() -> unit { let q0 = f(u16(0)); assert(q0 == u16(9)); let q1 = f(u16(3)); assert(q1 == u16(3)); unit }
