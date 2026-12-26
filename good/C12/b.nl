unchecked extern(c) fn x_flip(s: span<write,bool>) -> unit;
unchecked extern(c) fn x_mask(s: span<write,byte>, v: m8) -> unit;
unchecked extern(c) fn x_add(s: span<write,m32>, v: m32) -> m32;
fn flags() -> bool {
    let f = Array<bool,2>{true, false};
    loan_write(f) { |r|
        let s = array_span(r);
        x_flip(s);
        read(element(s, usize(1)))
    }
}
fn low(v: u8) -> u8 {
    let b = Array<byte,2>{byte(v), byte(u8(1))};
    let b0 = loan_write(b) { |r|
        let s = array_span(r);
        x_mask(s, m8(15));
        read(element(s, usize(0)))
    };
    return u8(b0);
}
export(c) fn go(v: u8, w: m32) -> m32 {
    let ok = flags();
    let l = low(v);
    let m = Array<m32,2>{w, m32(4294967295)};
    let t = loan_write(m) { |r| x_add(array_span(r), m32(2)) };
    if (ok) {
        if (l == u8(11)) { t } else { t + m32(1) }
    } else { m32(0) }
}
