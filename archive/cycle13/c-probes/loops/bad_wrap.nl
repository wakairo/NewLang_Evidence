export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
let y = u32(200000); let k = loop (i=usize(0), a=u32(1)) { if (i < n) { let b = a * u32(3); continue(i+usize(1), b); } else { break a; } }; usize(k)
}
