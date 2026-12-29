struct P { a: usize, b: usize }
fn step1(a: usize) -> usize { if (a > usize(0)) { a - usize(1) } else { a } }
fn f(x: usize, k: bool, d: usize, o: Option<usize>, t: span<read,u8>) -> u8 { if (x < usize(8)) { let v0 = if (k) { x } else { usize(0) }; let v1 = step1(v0); let v2 = loop (i2 = usize(0)) { if (i2 < v1) { continue(i2 + usize(1)); } else { break i2; } };  u8(usize(5) - v2) } else { u8(4) } }
fn main() -> unit { unit }
