fn conv(a: i32, n: i32) -> u8 {
    if (n > i32(100)) { return u8(0); } else { unit };
    if (a < i32(0) || a >= n) { return u8(0); } else { unit };
    u8(a)
}
fn mid(lo: i32, hi: i32) -> i32 {
    if (lo > hi || lo < i32(0)) { return i32(0); } else { unit };
    hi - lo
}
fn clamp(x: i64, lo: i64, hi: i64) -> i64 { if (x < lo) { lo } else { if (x > hi) { hi } else { x } } }
fn neg(x: i32, y: i32) -> i32 {
    if (x > y || y > i32(5) || x < i32(-7)) { return i32(0); } else { unit };
    let z = if (x < y) { x } else { y };
    z * i32(100000000)
}
fn main() -> unit { unit }
