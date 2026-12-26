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
    let e = Array<u32,0>{};
    loan_write(e) { |w| let s = array_span(w); relay_call(s) };
    let a = Array<u32,1>{u32(7)};
    loan_write(a) { |w| let s = array_span(w); relay_call(s) };
    let a0 = loan_read(a) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(a0 == u32(7));
    unit
}
