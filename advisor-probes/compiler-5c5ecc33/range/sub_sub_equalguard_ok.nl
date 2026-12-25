fn f(a: ref<read,Array<u8,8>>, off: usize, n: usize) -> m32 {
 let s = array_span(a);
 if (off <= n) { if (n <= usize(8)) { let q = subspan(s, off, n - off); if (usize(1) < len(q)) { let z = subspan(q, usize(1), len(q) - usize(1)); if (usize(0) <= len(z)) { let v = read(element(z, usize(0))); m32(1) } else { m32(0) } } else { m32(0) } } else { m32(0) } } else { m32(0) }
}
fn main() -> unit { let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)}; let x = loan_read(a) { |r| f(r, usize(2), usize(6)) }; assert(x == m32(1)); unit }
