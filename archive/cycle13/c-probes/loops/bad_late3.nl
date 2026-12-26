export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
let k = loop (i=usize(0)) { if (i == usize(3)) { break n; } else { unit }; let r = n % usize(4); if (r < len(s)) { continue(i+usize(1)); } else { return usize(0); }; }; let e = read(element(s, n % usize(4))); usize(e)
}
