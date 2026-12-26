fn quotient(a: i32, b: i32) -> Result<i32,u8> {
    if (b == i32(0)) { return Result<i32,u8>::Err(u8(1)); } else {
        if (a == i32(-2147483648)) { return Result<i32,u8>::Err(u8(2)); } else { return Result<i32,u8>::Ok(a / b); }
    }
}
fn scaled(v: i32, r: i32) -> i32 {
    if (v > i32(-1000) && v < i32(1000) && r > i32(-300) && r < i32(300)) {
        let big = v * i32(1000);
        big + r
    } else { i32(0) }
}
fn twice(a: i32, b: i32) -> Result<i32,u8> {
    let q = match quotient(a, b) {
        Ok(v) => { v },
        Err(e) => { return Result<i32,u8>::Err(e); },
    };
    let r = if (b == i32(0)) { i32(0) } else { a % b };
    match quotient(q, i32(2)) {
        Ok(v) => {
            if (v > i32(-1000) && v < i32(1000) && r > i32(-300) && r < i32(300)) {
                Result<i32,u8>::Ok(scaled(v, r))
            } else { Result<i32,u8>::Err(u8(3)) }
        },
        Err(e) => { Result<i32,u8>::Err(e) },
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let l = len(s); let n = if (l < usize(100)) { i32(l) } else { i32(100) };
    let top = i32(-7) * n;
    match twice(top, i32(x)) {
        Ok(v) => { if (v <= i32(0) && v > i32(-2000000)) { usize(i32(0) - v) } else { usize(7000000) } },
        Err(e) => { usize(e) + usize(8000000) },
    }
}
