unchecked extern(c) fn x_pick(n: usize) -> usize;
export(c) fn go(nonnull s: span<read,u8>) -> u8 {
    let i = x_pick(len(s));
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}
