unchecked extern(c) fn x_move(dst: span<write,u8>, src: span<read,u8>) -> unit;
export(c) fn go(nonnull s: span<write,u8>) -> bool {
    let t = s;
    x_move(s, t);
    return true;
}
