fn find_gap(s: span<read,bool>) -> usize {
    let n = len(s);
    let at = loop (i = usize(0)) {
        if (i < n) {
            if (read(element(s, i))) {
                continue(i + usize(1));
            } else {
                break i;
            }
        } else {
            break false;
        }
    };
    if (at < n) {
        at
    } else {
        usize(99)
    }
}
fn main() -> unit {
    let a = Array<bool,4>{true, true, false, true};
    let x = loan_read(a) { |r| find_gap(array_span(r)) };
    assert(x == usize(2));
    let e = Array<bool,1>{true};
    let y = loan_read(e) { |r| find_gap(array_span(r)) };
    assert(y == usize(99));
    unit
}
