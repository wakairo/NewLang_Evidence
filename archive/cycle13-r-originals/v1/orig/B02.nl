fn is_blank(c: u8) -> bool {
    c == u8(32) || c == u8(9) || c == u8(10) || c == u8(13)
}

fn trimmed_len(s: span<read,u8>) -> usize {
    let n = len(s);
    loop (end = n) {
        if (end > usize(0)) {
            let last = end - usize(1);
            assert(last < n);
            if (is_blank(read(element(s, last)))) {
                continue(last);
            } else {
                return end;
            }
        } else {
            return usize(0);
        }
    }
}
fn main() -> unit {
    let s0 = Array<u8,8>{u8(97), u8(98), u8(32), u8(99), u8(32), u8(9), u8(13), u8(10)};
    let n0 = loan_read(s0) { |r| trimmed_len(array_span(r)) };
    assert(n0 == usize(4));
    let s1 = Array<u8,3>{u8(32), u8(32), u8(32)};
    let n1 = loan_read(s1) { |r| trimmed_len(array_span(r)) };
    assert(n1 == usize(0));
    let s2 = Array<u8,0>{};
    let n2 = loan_read(s2) { |r| trimmed_len(array_span(r)) };
    assert(n2 == usize(0));
    let s3 = Array<u8,1>{u8(120)};
    let n3 = loan_read(s3) { |r| trimmed_len(array_span(r)) };
    assert(n3 == usize(1));
    unit
}
