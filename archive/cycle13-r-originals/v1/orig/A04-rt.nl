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
fn relay_call(s: span<read,u8>, x: u8) -> Option<usize> {
    index_of(s, x)
}
fn main() -> unit {
    let a = Array<u8,4>{u8(4), u8(5), u8(7), u8(7)};
    let h = loan_read(a) { |r| let s = array_span(r); relay_call(s, u8(7)) };
    let h_at = match h {
        None => { usize(99) },
        Some(k) => { k },
    };
    assert(h_at == usize(2));
    let m = loan_read(a) { |r| let s = array_span(r); relay_call(s, u8(8)) };
    let m_at = match m {
        None => { usize(99) },
        Some(k) => { k },
    };
    assert(m_at == usize(99));
    unit
}
