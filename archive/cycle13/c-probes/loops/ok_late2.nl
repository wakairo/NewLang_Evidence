export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
let k = loop (i=usize(0)) { if (len(t) == usize(0)) { return n; } else { unit }; let l = if (n < len(s)) { n } else { return usize(0); }; break l; }; let e = read(element(s,k)); usize(e)
}
