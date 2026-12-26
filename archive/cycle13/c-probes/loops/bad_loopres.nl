export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
let k = loop (i=usize(0)) { if (i < len(s)) { continue(i + usize(1)); } else { break i + usize(1); } }; len(s) - k
}
