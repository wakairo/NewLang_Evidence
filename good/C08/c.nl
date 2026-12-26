unchecked extern(c) fn x_rot(a: ref<write,Array<u8,4>>) -> unit;
unchecked extern(c) fn x_rotn(a: span<write,u8>) -> unit;
export(c) fn go(nonnull out: ref<write,Array<u8,4>>) -> unit {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    loan_write(a) { |w| mid(w) };
    let s = array_span(out);
    loan_read(a) { |r| copy_elements(s, array_span(r)) };
}
fn mid(a: ref<write,Array<u8,4>>) -> unit { x_rot(a) }
