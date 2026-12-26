export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
if (n > len(s)) { return usize(99); } else { unit };
let k = loop (i=usize(0), a=n) { let r = loop (j=usize(0)) { if (j < a) { let e = read(element(s,j)); if (e == u8(0)) { break j; } else { continue(j+usize(1)); } } else { break j; } }; break r; }; len(s) - k
}
