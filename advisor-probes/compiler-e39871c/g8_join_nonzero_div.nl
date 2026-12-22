fn f(n: u8, d: u8) -> u8 { let e = if (d == u8(0)) { u8(1) } else { d }; n / e }
fn main() -> unit { let z = f(u8(9), u8(0)); assert(z == u8(9)); unit }
