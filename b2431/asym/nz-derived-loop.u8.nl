fn f(x: u8) -> u8 { loop (n = u8(0)) { if (n < u8(2)) { continue(n + u8(1)); } else { if (x > u8(0) && x < u8(9)) { let d = x + u8(1); let a = u8(16) / d; break a; } else { break u8(4); } } } }
fn main() -> unit { let q = f(u8(3)); assert(q == u8(4)); unit }
