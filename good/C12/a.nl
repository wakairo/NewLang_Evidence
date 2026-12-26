unchecked extern(c) fn x_flip(s: span<write,bool>) -> unit;
unchecked extern(c) fn x_mask(s: span<write,byte>, v: m8) -> unit;
unchecked extern(c) fn x_add(s: span<write,m32>, v: m32) -> m32;
export(c) fn go(v: u8, w: m32) -> m32 {
    let f = Array<bool,2>{true, false};
    loan_write(f) { |r| x_flip(array_span(r)) };
    let b = Array<byte,2>{byte(v), byte(u8(1))};
    loan_write(b) { |r| x_mask(array_span(r), m8(15)) };
    let m = Array<m32,2>{w, m32(4294967295)};
    let t = loan_write(m) { |r| x_add(array_span(r), m32(2)) };
    let f1 = loan_read(f) { |r| read(element(array_span(r), usize(1))) };
    let b0 = loan_read(b) { |r| read(element(array_span(r), usize(0))) };
    if (f1) {
        if (u8(b0) == u8(11)) { t } else { t + m32(1) }
    } else { m32(0) }
}
