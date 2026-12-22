struct P { a: u8, b: u8 }
fn f(x: u8, k: usize) -> u8 { let p = P { a: x, b: u8(1) }; loop (i = usize(0), q = p) { if (i < k) { continue(i + usize(1), q); } else { break q@a; } } }
fn main() -> unit { let r0 = f(u8(7), usize(0)); assert(r0 == u8(7)); let r1 = f(u8(7), usize(3)); assert(r1 == u8(7)); unit }
