struct R { a: usize, b: usize }
fn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }
fn see(x: u8) -> unit { unit }
fn f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize { match opt(c, n) { None => { usize(0) }, Some(y) => { let k = { if (usize(0) < len(s)) { unit } else { return usize(0); }; loop (i = usize(0), a = usize(0)) { if (c) { break a; } else { unit }; let r = n % len(s); let e = read(element(s, a)); if (e < u8(3)) { break r; } else { continue(i + usize(1), r); } } }; let e9 = read(element(s, k)); k }, } }
fn main() -> unit { unit }
