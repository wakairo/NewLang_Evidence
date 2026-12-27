fn f(n: usize, k: m32) -> m32 { if (n == usize(0)) { k } else { let r = f(n - usize(1), k + m32(3)); r * m32(5) } }
fn w(k: m32) -> m32 { let r = f(usize(2), k); r + m32(1) }
fn v(k: m32) -> m32 { let r = w(k); let s = w(r); r + s }
fn main() -> unit { let t = loop (i = usize(0), a = m32(1)) { if (i < usize(40000000)) { let b = v(a); continue(i + usize(1), b); } else { break a; } }; assert(t != m32(12345)); unit }
