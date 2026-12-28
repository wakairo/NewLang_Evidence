fn is_digit(b: u8) -> bool { if (b >= u8(48)) { b <= u8(57) } else { false } }
fn digits_end(s: span<read,u8>, from: usize) -> usize {
    loop (at = from) {
        if (at >= len(s)) { return at; } else { unit };
        if (is_digit(read(element(s, at)))) { continue(at + usize(1)); } else { return at; }
    }
}
fn digits(s: span<read,u8>, from: usize) -> usize {
    let whole = digits_end(s, from);
    return whole - from;
}
