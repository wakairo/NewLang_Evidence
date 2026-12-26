fn f(now: usize, n: usize) -> u8 { if (n <= usize(256)) { if (now <= n) { u8(now) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { let x = f(usize(7), usize(9)); assert(x == u8(7)); }
