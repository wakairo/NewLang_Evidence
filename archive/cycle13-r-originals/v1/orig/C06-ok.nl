fn count_lines(s: span<read,u8>) -> m64 {
    loop (i = usize(0), lines = m64(0), open = false) {
        if (i < len(s)) {
            let c = read(element(s, i));
            if (c == u8(10)) {
                continue(i + usize(1), lines + m64(1), false);
            } else {
                continue(i + usize(1), lines, true);
            }
        } else {
            if (open) {
                break lines + m64(1);
            } else {
                break lines;
            }
        }
    }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(97), u8(10), u8(10), u8(98)};
    let x = loan_read(a) { |r| count_lines(array_span(r)) };
    assert(x == m64(3));
    let e = Array<u8,0>{};
    let y = loan_read(e) { |r| count_lines(array_span(r)) };
    assert(y == m64(0));
    unit
}
