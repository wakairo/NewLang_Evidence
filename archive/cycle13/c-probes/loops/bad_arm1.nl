export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize) -> usize {
let k = if (n < len(s)) { n } else { len(t) }; let e = read(element(s,k)); usize(e)
}
