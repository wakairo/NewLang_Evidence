fn copy(dst: ref<write,Array<u8,8>>, src: ref<read,Array<u8,8>>, n: usize) -> unit {
    let d = array_span(dst);
    let s = array_span(src);
    loop (i = usize(0)) {
        if (i < n) {
            if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { break unit; }
        } else { break unit; }
    }
}
fn main() -> unit {
    let a = Array<u8,8>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8)};
    let b = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    loan_write(b) { |d| loan_read(a) { |s| copy(d, s, usize(5)) } };
    let x = loan_read(b) { |r| let s = array_span(r); read(element(s, usize(4))) };
    assert(x == u8(5));
    unit
}
