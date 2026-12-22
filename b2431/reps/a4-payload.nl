sum S { A, B(bool) }
fn f(x: u8) -> u8 { match S::B(x < u8(10)) { A => { u8(0) }, B(c) => { if (c) { x + u8(246) } else { u8(0) } } } }
fn main() -> unit { let a = f(u8(3)); let b = f(u8(200)); assert(a == u8(249)); assert(b == u8(0)); unit }
