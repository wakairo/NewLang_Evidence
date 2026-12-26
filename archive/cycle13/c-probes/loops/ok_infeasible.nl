export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
if (n > len(s)) { return usize(99); } else { unit };
if (len(s)==usize(0)) { return usize(0); } else { unit }; let k = loop (i=usize(0)) { if (i > n) { break len(s); } else { unit }; if (i < n) { continue(i + usize(1)); } else { break usize(0); }; }; let e = read(element(s,k)); usize(e)
}
