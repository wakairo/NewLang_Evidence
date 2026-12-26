struct R { a: usize, b: usize }
fn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }
fn see(x: u8) -> unit { unit }
fn f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize { let k = if (c) { if (n <= len(s)) { loop (i = usize(0), m = usize(1)) { let y = if (usize(0) < m) { m - usize(1) } else { m }; let r = len(s) - y; if (i < usize(2)) { continue(i + usize(1), y); } else { break y; } } } else { return usize(0); } } else { return usize(0); }; let g = len(s) - k;  k }
fn main() -> unit { unit }
