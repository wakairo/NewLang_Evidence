fn f(x: u8) -> u8 { let d = if (x == u8(0)) { u8(1) } else { x }; u8(9) / d }
fn main() -> unit { let q0 = f(u8(0)); assert(q0 == u8(9)); let q1 = f(u8(3)); assert(q1 == u8(3)); unit }
