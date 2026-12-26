fn index_of(s: span<read,u8>, x: u8) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(4), u8(5), u8(7), u8(7)};
    let h = loan_read(a) { |r| let s = array_span(r); index_of(s, u8(7)) };
    let at = match h {
        Some(k) => { k },
    };
    assert(at == usize(2));
    unit
}
