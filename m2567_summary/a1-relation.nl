fn low(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
export(c) fn top(nonnull s: span<read,u8>, n: usize) -> u8 {
    let k = low(n, len(s));
    let t = subspan(s, usize(0), k);
    if (usize(0) < len(t)) { read(element(t, usize(0))) } else { u8(0) }
}
