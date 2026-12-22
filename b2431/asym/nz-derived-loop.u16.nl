fn f(x: u16) -> u16 { loop (n = u16(0)) { if (n < u16(2)) { continue(n + u16(1)); } else { if (x > u16(0) && x < u16(9)) { let d = x + u16(1); let a = u16(16) / d; break a; } else { break u16(4); } } } }
fn main() -> unit { let q = f(u16(3)); assert(q == u16(4)); unit }
