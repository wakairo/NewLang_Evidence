unchecked extern(c) fn x_neg(s: span<write,i16>) -> usize;
fn part(s: span<write,i16>, at: usize, n: usize) -> usize {
    if (at > len(s)) { return usize(200); } else { };
    let room = len(s) - at;
    if (n > room) { return usize(100); } else { };
    let p = subspan(s, at, n);
    return x_neg(p);
}
export(c) fn go(nonnull s: span<write,i16>, at: usize, n: usize) -> usize {
    let r = part(s, at, n);
    r
}
