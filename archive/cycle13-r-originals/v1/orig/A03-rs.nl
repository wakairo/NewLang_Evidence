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
    let e = Array<u8,0>{};
    loan_write(e) { |w| let s = array_span(w); relay_call(s) };
    let a = Array<u8,1>{u8(7)};
    loan_write(a) { |w| let s = array_span(w); relay_call(s) };
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == u8(7));
    unit
}
