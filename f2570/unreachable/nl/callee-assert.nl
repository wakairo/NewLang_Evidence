fn clamp(n: usize) -> usize { assert(n < usize(5)); n }
fn g(n: usize) -> u8 { let k = clamp(n); if (k >= usize(5)) { u8(99) } else { u8(1) } }
fn main() -> unit { let r = g(usize(7)); assert(r == u8(99)) }
