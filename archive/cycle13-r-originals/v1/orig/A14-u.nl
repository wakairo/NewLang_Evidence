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
    let r0 = scale_clamped(u32(1000), u32(3), u32(7));
    assert(r0 == u32(428));
    let r1 = scale_clamped(u32(4000000000), u32(2), u32(1));
    assert(r1 == u32(4294967295));
    let r2 = scale_clamped(u32(5), u32(5), u32(0));
    assert(r2 == u32(0));
    let r3 = scale_clamped(u32(4294967295), u32(4294967295), u32(4294967295));
    assert(r3 == u32(4294967295));
    unit
}
struct Unrelated { flag: bool, width: u16 }

sum UnrelatedState { Idle, Busy(u8), }

fn unrelated_twice(x: u16) -> m16 {
    m16(x) + m16(x)
}

fn unrelated_level(s: UnrelatedState) -> u8 {
    match s {
        Idle => { u8(0) },
        Busy(n) => { n },
    }
}

fn unrelated_width(u: Unrelated) -> u16 {
    if (u@flag) { u@width } else { u16(0) }
}
