struct T { a: u8, b: u8, c: u8, d: u8, e: u8, f: u8, g: u8, h: u8, i: u8, j: u8, k: u8 }
fn f(n: usize) -> u8 { loop (i = usize(0), t = T { a: u8(1), b: u8(1), c: u8(1), d: u8(1), e: u8(1), f: u8(1), g: u8(1), h: u8(1), i: u8(1), j: u8(1), k: u8(0) }) { let a = t@a; let q = u8(9) / a; if (i < n) { let s = T { a: t@b, b: t@c, c: t@d, d: t@e, e: t@f, f: t@g, g: t@h, h: t@i, i: t@j, j: t@k, k: u8(0) }; continue(i + usize(1), s); } else { break q; } } }
fn main() -> unit { unit }
