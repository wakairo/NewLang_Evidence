fn f(x: u8) -> u8 { let c = x < u8(10); if (c) { x + u8(246) } else { u8(0) } }
fn main() -> unit { let a = f(u8(3)); let b = f(u8(200)); assert(a == u8(249)); assert(b == u8(0)); unit }
