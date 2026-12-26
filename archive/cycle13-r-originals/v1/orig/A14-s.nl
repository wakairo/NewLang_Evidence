fn scale_clamped(x: u32, num: u32, den: u32) -> u32 {
    let wide = u64(x) * u64(num);
    let by = u64(den);
    if (by == u64(0)) {
        u32(0)
    } else {
        let q = wide / by;
        if (q <= u64(4294967295)) {
            u32(q)
        } else {
            u32(4294967295)
        }
    }
}
fn main() -> unit {
    let r0 = scale_clamped(u32(0), u32(1), u32(1));
    assert(r0 == u32(0));
    let r1 = scale_clamped(u32(1), u32(1), u32(1));
    assert(r1 == u32(1));
    unit
}
