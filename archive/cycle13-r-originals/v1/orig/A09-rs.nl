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
    let a = Array<u8,1>{u8(1)};
    let b = Array<u8,0>{};
    let n = loan_write(a) { |w| loan_read(b) { |r| relay_call(array_span(w), array_span(r)) } };
    assert(n == usize(0));
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == u8(1));
    unit
}
