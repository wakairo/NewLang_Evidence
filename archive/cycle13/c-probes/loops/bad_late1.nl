export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
let k = loop (i=usize(0)) { if (i == n) { break i; } else { unit }; if (i >= len(s)) { return usize(0); } else { unit }; continue(i+usize(1)); }; let e = read(element(s,k)); usize(e)
}
