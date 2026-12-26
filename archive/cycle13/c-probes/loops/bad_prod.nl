export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
if (len(s) > usize(1000)) { return usize(0); } else { unit }; if (n < len(s)) { let j = n * usize(2); if (j <= len(s)) { let e = read(element(s,j)); usize(e) } else { usize(1) } } else { usize(0) }
}
