struct R { a: usize, b: usize }
fn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }
fn see(x: u8) -> unit { unit }
fn f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize { let b0 = loop (z = usize(0)) { if (z < usize(0)) { continue(z + usize(1)); } else { break z; } }; let k = { loop (i = usize(0), k = usize(0)) { if (c) { if (read(element(s, i)) == u8(0)) { continue(i + usize(1), k); } else { continue(i + usize(1), k + usize(1)); } } else { break k; } } }; let g = len(s) - k; k }
fn main() -> unit { unit }
