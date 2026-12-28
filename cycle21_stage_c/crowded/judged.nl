fn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }
fn f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize { match opt(c, n) { None => { usize(0) }, Some(y) => {
let k = { loop (i = usize(0), a = usize(0), b = usize(0)) { if (i == len(s)) { let m = if (c) { let x = len(s) - i; if (x == usize(1)) { break b; } else { unit }; i + usize(1) } else { a }; continue(i + usize(1), m, a); } else { break b; } } }; let q = subspan(s, usize(0), k);
if (n < n) { let r = usize(0); let x = if (r <= n) { r } else { n }; let z = usize(9) / { x + usize(0) }; unit } else { unit };
k }, } }
fn main() -> unit { unit }
