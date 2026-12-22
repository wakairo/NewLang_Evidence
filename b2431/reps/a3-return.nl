fn small(x: u8) -> bool { x < u8(10) }
fn f(x: u8) -> u8 { if (small(x)) { x + u8(246) } else { u8(0) } }
fn main() -> unit { let a = f(u8(3)); let b = f(u8(200)); assert(a == u8(249)); assert(b == u8(0)); unit }
