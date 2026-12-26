unchecked extern(c) fn x_move(dst: span<write,u8>, src: span<read,u8>) -> unit;
export(c) fn go(nonnull s: span<write,u8>, i: usize, j: usize, n: usize) -> bool {
    if (i > len(s)) { return false; } else { };
    if (j > len(s)) { return false; } else { };
    let ri = len(s) - i;
    let rj = len(s) - j;
    if (n > ri) { return false; } else { };
    if (n > rj) { return false; } else { };
    let d = subspan(s, i, n);
    let e = subspan(s, j, n);
    x_move(d, e);
    return true;
}
