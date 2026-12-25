export(c) fn clamp_level(x: i32, lo: i32, hi: i32) -> i32 {
    if (x < lo) { return lo; } else { };
    if (x > hi) { hi } else { x }
}

export(c) fn next_ticket(t: m32) -> m32 {
    t + m32(1)
}

export(c) fn half_up(n: u64) -> u64 {
    let half = n / u64(2);
    let odd = n % u64(2);
    half + odd
}

export(c) fn flip_flag(on: bool) -> bool {
    if (on) { false } else { true }
}

export(c) fn swap_nibbles(b: byte) -> byte {
    let v = u8(b);
    let high = v / u8(16);
    let low = v % u8(16);
    let moved = low * u8(16);
    byte(moved + high)
}

export(c) fn pages_for(bytes: usize) -> usize {
    let whole = bytes / usize(4096);
    let rest = bytes % usize(4096);
    if (rest == usize(0)) { whole } else { whole + usize(1) }
}
