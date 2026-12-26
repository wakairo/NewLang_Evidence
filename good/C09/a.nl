unchecked extern(c) fn x_neg(s: span<write,i16>) -> usize;
export(c) fn go(nonnull s: span<write,i16>, at: usize, n: usize) -> usize {
    if (at <= len(s)) {
        let room = len(s) - at;
        if (n <= room) { x_neg(subspan(s, at, n)) } else { usize(100) }
    } else { usize(200) }
}
