export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
if (n > len(s)) { return usize(99); } else { unit };
loop (i=usize(0), a=n, b=usize(0)) { let q = len(s)-a; if (i<usize(3)) { if (i == usize(1)) { continue(i+usize(1), len(t), a); } else { continue(i+usize(1), b, a); } } else { break q; } }
}
