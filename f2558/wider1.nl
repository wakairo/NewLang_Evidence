struct R { a: usize, b: usize }
fn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }
fn see(x: u8) -> unit { unit }
fn f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize { let k = if (c) { if (n <= len(s)) { loop (i = usize(0)) { if (n < len(s)) { unit } else { return usize(0); }; let y = if (c) { len(s) - n } else { len(s) - i }; if (c) { if (n < len(s)) { break len(s); } else { unit }; continue(i + usize(1)); } else { break y; } } } else { return usize(0); } } else { usize(0) }; let g = if (n < len(s)) { read(element(s, n)) } else { u8(0) }; if (k <= len(s)) { let w = subspan(s, usize(0), len(s) - k); unit } else { unit };  k }
fn main() -> unit { unit }
