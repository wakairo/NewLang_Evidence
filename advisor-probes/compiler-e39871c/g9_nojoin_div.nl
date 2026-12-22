fn f(n: u8, d: u8) -> u8 { if (d == u8(0)) { n } else { n / d } }
fn main() -> unit { let z = f(u8(9), u8(0)); assert(z == u8(9)); unit }
