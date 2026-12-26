unchecked extern(c) fn x_pick(n: usize) -> usize;
fn at(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}
export(c) fn go(nonnull s: span<read,u8>) -> u8 { at(s, x_pick(len(s))) }
