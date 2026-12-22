fn f(c: bool, x: u8) -> u8 { let i = if (c) { x } else { u8(1) }; if (i < u8(200)) { i + u8(1) } else { let q = i - u8(200); q } }
fn main() -> unit { let a = f(u8(1) < u8(2), u8(255)); assert(a == u8(55)); let b = f(u8(2) < u8(1), u8(255)); assert(b == u8(2)); unit }
