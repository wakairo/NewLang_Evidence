fn rotate_left(x: u32, by: usize) -> u32 {
    let k = by % usize(32);
    if (k == usize(0)) {
        x
    } else {
        let back = usize(32) - k;
        let high = x << k;
        let low = x >> back;
        let both = m32(high) + m32(low);
        u32(both)
    }
}
fn main() -> unit {
    let a = rotate_left(u32(2147483649), usize(1));
    assert(a == u32(3));
    let z = rotate_left(u32(305419896), usize(40));
    assert(z == u32(878082066));
    let s = rotate_left(u32(9), usize(64));
    assert(s == u32(9));
    unit
}
