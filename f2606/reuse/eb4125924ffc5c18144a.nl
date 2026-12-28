struct R { a: usize, b: usize }
fn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }
fn see(x: u8) -> unit { unit }
fn f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize { let k = match opt(c, n) { None => { usize(0) }, Some(y) => { if (n <= len(s)) { unit } else { return usize(0); }; let m = loop (i = n) { if (c) { break i; } else { unit }; if (i == usize(0)) { break i; } else { unit }; continue(i - usize(1)); }; loop (j = usize(0), a = m) { if (j < a) { let e = read(element(s, j)); continue(j + usize(1), a); } else { break j; } } }, }; let q = subspan(s, usize(0), k); let g = len(s) + k; k }
fn main() -> unit { unit }
