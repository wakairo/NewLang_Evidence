fn digit_char(d: u32) -> u8 {
    if (d >= u32(16)) { return u8(63); } else { };
    let base = if (d > u32(9)) { u8(87) } else { u8(48) };
    base + u8(d)
}
fn digits_needed(n: u32, hex: bool) -> usize {
    let base = if (hex) { u64(16) } else { u64(10) };
    loop (width = usize(1), limit = base) {
        if (u64(n) < limit) { return width; } else { };
        if (width >= usize(10)) { return usize(10); } else { };
        assert(limit <= u64(4294967295));
        continue(width + usize(1), limit * base);
    }
}
