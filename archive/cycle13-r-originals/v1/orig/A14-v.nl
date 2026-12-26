fn scale_clamped(x: u32, num: u32, den: u32) -> u32 {
    let wide = u64(x) * u64(num);
    let by = u64(den);
    let q = wide / by;
    if (q <= u64(4294967295)) {
        u32(q)
    } else {
        u32(4294967295)
    }
}
