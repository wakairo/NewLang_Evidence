unchecked extern(c) fn x_pick(n: usize) -> usize;
export(c) fn go(nonnull s: span<read,u8>) -> u8 {
    let n = len(s);
    let i = x_pick(n);
    if (i >= n) { return u8(255); } else { };
    let j = i;
    return read(element(s, j));
}
