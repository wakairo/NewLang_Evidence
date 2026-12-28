fn add_limited(a: u32, b: u32) -> u32 {
    let wide = u64(a) + u64(b);
    if (wide > u64(4294967295)) { return u32(4294967295); } else { };
    u32(wide)
}
