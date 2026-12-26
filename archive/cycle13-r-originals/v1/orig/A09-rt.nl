fn copy_prefix(dst: span<write,u8>, src: span<read,u8>) -> usize {
    let room = len(dst);
    let want = len(src);
    if (want <= room) {
        copy_elements(subspan(dst, usize(0), want), src);
        want
    } else {
        copy_elements(dst, subspan(src, usize(0), room));
        room
    }
}
fn relay_call(dst: span<write,u8>, src: span<read,u8>) -> usize {
    copy_prefix(dst, src)
}
fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let b = Array<u8,2>{u8(7), u8(8)};
    let n = loan_write(a) { |w| loan_read(b) { |r| relay_call(array_span(w), array_span(r)) } };
    assert(n == usize(2));
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == u8(7));
    let a1 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(a1 == u8(8));
    let a2 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(a2 == u8(3));
    let c = Array<u8,2>{u8(1), u8(2)};
    let e = Array<u8,3>{u8(4), u8(5), u8(6)};
    let m = loan_write(c) { |w| loan_read(e) { |r| relay_call(array_span(w), array_span(r)) } };
    assert(m == usize(2));
    let c0 = loan_read(c) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(c0 == u8(4));
    let c1 = loan_read(c) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(c1 == u8(5));
    unit
}
