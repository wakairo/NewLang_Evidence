struct P { a: usize, b: usize }
fn f(x: usize, k: bool, d: usize, o: Option<usize>, t: span<read,u8>) -> u8 { if (x < usize(8)) {  if (k) { let v1 = if (d < x) { x - d } else { x }; let v2 = loop (i2 = usize(0)) { if (i2 < v1) { continue(i2 + usize(1)); } else { break i2; } };  u8(usize(6) - v2) } else { u8(0) } } else { u8(4) } }
fn main() -> unit { unit }
