fn count_matches(s: Option<span<read,u8>>, x: u8) -> usize {
    match s {
        None => { usize(0) },
        Some(t) => {
            let n = len(t);
            loop (i = usize(0), c = usize(0)) {
                if (i < n) {
                    if (read(element(t, i)) == x && c < n) {
                        continue(i + usize(1), c + usize(1));
                    } else {
                        continue(i + usize(1), c);
                    }
                } else {
                    break c;
                }
            }
        },
    }
}
fn relay_call(s: Option<span<read,u8>>, x: u8) -> usize {
    count_matches(s, x)
}
fn main() -> unit {
    let a = Array<u8,5>{u8(3), u8(1), u8(3), u8(3), u8(2)};
    let x = loan_read(a) { |r| let s = array_span(r); relay_call(Option<span<read,u8>>::Some(s), u8(3)) };
    assert(x == usize(3));
    let y = loan_read(a) { |r| let s = array_span(r); relay_call(Option<span<read,u8>>::Some(s), u8(4)) };
    assert(y == usize(0));
    unit
}
