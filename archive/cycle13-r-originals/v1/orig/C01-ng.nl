fn last_index(s: span<read,u8>, x: u8, missing: usize) -> usize {
    loop (end = len(s)) {
        if (end == usize(0)) {
            return missing;
        } else {
        };
        let at = end - usize(1);
        if (at < len(s)) {
            let c = read(element(s, end));
            if (c == x) {
                return at;
            } else {
                continue(at);
            }
        } else {
            return missing;
        }
    }
}
fn main() -> unit {
    let a = Array<u8,5>{u8(97), u8(47), u8(98), u8(47), u8(99)};
    let x = loan_read(a) { |r| last_index(array_span(r), u8(47), usize(99)) };
    assert(x == usize(3));
    let y = loan_read(a) { |r| last_index(array_span(r), u8(46), usize(99)) };
    assert(y == usize(99));
    unit
}
