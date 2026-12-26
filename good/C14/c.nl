unchecked extern(c) fn x_move(dst: span<write,u8>, src: span<read,u8>) -> unit;
fn mid(d: span<write,u8>, e: span<read,u8>) -> unit { x_move(d, e) }
export(c) fn go(nonnull s: span<write,u8>) -> bool {
    mid(s, s);
    true
}
