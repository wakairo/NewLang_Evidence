struct P { a: u8, b: u8 }
fn f(x: u8, k: usize) -> u8 { loop (i = usize(0), q = P { a: u8(1), b: u8(2) }) { if (i < k) { continue(i + usize(1), P { a: x, b: u8(2) }); } else { break q@a; } } }
fn main() -> unit { let r0 = f(u8(7), usize(0)); assert(r0 == u8(1)); let r1 = f(u8(7), usize(1)); assert(r1 == u8(7)); let r2 = f(u8(7), usize(3)); assert(r2 == u8(7)); unit }
