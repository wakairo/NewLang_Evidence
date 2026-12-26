fn f(a: u8) -> u8 { assert(a < u8(9)); { if (a == u8(3)) { return a; } else { a } } + a }
fn main() -> unit { let x = f(u8(3)); assert(x == u8(3)) }
