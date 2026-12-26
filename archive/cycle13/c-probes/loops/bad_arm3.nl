export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
if (len(s)==usize(0)) { return usize(0); } else { unit }; let k = if (n <= len(s)) { n } else { usize(0) }; let e = read(element(s,k)); usize(e)
}
