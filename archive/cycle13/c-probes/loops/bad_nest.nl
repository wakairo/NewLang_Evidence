export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
if (n > len(s)) { return usize(99); } else { unit };
loop (i=usize(0), a=n) { let k = loop (j=usize(0)) { if (j < a) { let e = read(element(s,j)); continue(j+usize(1)); } else { break j; } }; if (i<usize(3)) { continue(i+usize(1), len(t)); } else { break k; } }
}
