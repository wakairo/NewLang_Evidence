export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
if (n > len(s)) { return usize(99); } else { unit };
loop (i=usize(0), a=n, b=n) { let k = loop (j=a) { if (j < b) { let e = read(element(s,j)); continue(j+usize(1)); } else { break j; } }; let q = len(s) - k; if (i<usize(3)) { if (k < len(t)) { continue(i+usize(1), k + usize(1), b); } else { break k; } } else { break q; } }
}
