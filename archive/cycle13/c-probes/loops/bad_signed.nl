export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
let k = loop (i=i32(5)) { let u = usize(i); if (u < len(s)) { continue(i - i32(1)); } else { break u; } }; k
}
