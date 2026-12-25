fn rest(s: span<read,u8>) -> usize {
    let at = loop (i = usize(0)) {
        if (i < len(s)) {
            let v = read(element(s, i));
            if (v == u8(1)) { break i; } else { };
            if (v == u8(0)) {
                if (i < usize(1000)) { continue(i + usize(2)); } else { break i; }
            } else { continue(i + usize(1)); }
        } else { break i; }
    };
    len(s) - at
}

fn main() -> unit {
    let one = Array<u8,1>{u8(0)};
    let lost = loan_read(one) { |r| rest(array_span(r)) };
    unit
}
