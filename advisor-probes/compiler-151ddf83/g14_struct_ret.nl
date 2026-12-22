struct P { q: u8, r: u8 }
fn dm(x: u8, d: u8) -> P { if (d == u8(0)) { P { q: u8(0), r: u8(0) } } else { P { q: x / d, r: x % d } } }
fn f(x: u8) -> u8 { let p = dm(x, u8(10)); p@q + p@r }
fn main() -> unit { let z = f(u8(57)); assert(z == u8(12)); unit }
