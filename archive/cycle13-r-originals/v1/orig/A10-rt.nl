fn rotate_left_one(s: span<write,u32>) -> unit {
    let n = len(s);
    if (usize(0) < n) {
        let first = read(element(s, usize(0)));
        let last = loop (prev = usize(0), i = usize(1)) {
            if (i < n && prev < n) {
                let v = read(element(s, i));
                store(element(s, prev), v);
                continue(i, i + usize(1));
            } else {
                break prev;
            }
        };
        if (last < n) {
            store(element(s, last), first);
        } else {
        };
        unit
    } else {
        unit
    }
}
fn relay_call(s: span<write,u32>) -> unit {
    rotate_left_one(s)
}
fn main() -> unit {
    let a = Array<u32,4>{u32(1), u32(2), u32(3), u32(4)};
    loan_write(a) { |w| let s = array_span(w); relay_call(s) };
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == u32(2));
    let a1 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(a1 == u32(3));
    let a2 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(a2 == u32(4));
    let a3 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(3))) };
    assert(a3 == u32(1));
    unit
}
