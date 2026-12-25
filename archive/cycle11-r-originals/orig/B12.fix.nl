fn pick(s: span<read,u8>, x: u8) -> u8 {
    let at = loop (i = usize(0), found = len(s)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                continue(i + usize(1), i);
            } else {
                continue(i + usize(1), found);
            }
        } else { break found; }
    };
    if (at < len(s)) { read(element(s, at)) } else { u8(0) }
}

fn main() -> unit {
    let two = Array<u8,2>{u8(1), u8(2)};
    let lost = loan_read(two) { |r| pick(array_span(r), u8(9)) };
    unit
}
