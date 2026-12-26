fn rotate_left(x: u32, by: usize) -> u32 {
    let k = by % usize(32);
    let back = usize(32) - k;
    let high = x << k;
    let low = x >> back;
    let both = m32(high) + m32(low);
    u32(both)
}
