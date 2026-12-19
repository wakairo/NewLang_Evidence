fn g(n: u8) -> u32 { u32(n) + u32(1) }
fn signed(n: i8) -> i32 {
    let wide = i32(n);
    let copied = wide;
    copied - i32(5)
}
fn guarded(a: u16) -> u32 {
    if (a < u16(90)) {
        let same = a;
        let wide = u32(same);
        wide + u32(4294967206)
    } else {
        u32(0)
    }
}
fn main() -> unit {
    assert(g(u8(255)) == u32(256));
    assert(signed(i8(-128)) == i32(-133));
    assert(signed(i8(127)) == i32(122));
    assert(guarded(u16(89)) == u32(4294967295));
    assert(guarded(u16(90)) == u32(0));
    unit
}
