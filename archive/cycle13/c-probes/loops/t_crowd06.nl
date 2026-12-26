export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
if (n > len(s)) { return usize(99); } else { unit };
loop (i=usize(0), a=n, b=usize(0), a0 = usize(0), a1 = usize(1), a2 = usize(2), a3 = usize(3), a4 = usize(4), a5 = usize(5)) { let q = len(s)-a; if (i<usize(3)) { continue(i+usize(1), b, a, a1, a2, a3, a4, a5, a0); } else { break q; } }
}
