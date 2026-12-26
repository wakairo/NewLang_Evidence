fn reverse_bytes(s: span<write,u8>) -> unit {
    let n = len(s);
    loop (lo = usize(0), hi = n) {
        if (lo < hi) {
            let last = hi - usize(1);
            if (lo < n && last < n) {
                swap(element(s, lo), element(s, last));
                continue(lo + usize(1), last);
            } else {
                break unit;
            }
        } else {
            break unit;
        }
    }
}
fn relay_call(s: span<write,u8>) -> unit {
    reverse_bytes(s)
}
fn main() -> unit {
    let a = Array<u8,5>{u8(1), u8(2), u8(3), u8(4), u8(5)};
    loan_write(a) { |w| let s = array_span(w); relay_call(s) };
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == u8(5));
    let a1 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(a1 == u8(4));
    let a2 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(a2 == u8(3));
    let a3 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(3))) };
    assert(a3 == u8(2));
    let a4 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(4))) };
    assert(a4 == u8(1));
    unit
}
