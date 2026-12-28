struct R { a: usize, b: usize }
fn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }
fn see(x: u8) -> unit { unit }
fn f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize { match opt(c, n) { None => { usize(0) }, Some(y) => { let k = { loop (i = usize(0), a = usize(0)) { if (c) { break a; } else { unit }; if (c) { break i; } else { unit }; let r = len(s) - i; let j = i + usize(1); if (r == usize(1)) { break j; } else { continue(j, i); } } }; let q = subspan(s, usize(0), k); k }, } }
fn main() -> unit { unit }
