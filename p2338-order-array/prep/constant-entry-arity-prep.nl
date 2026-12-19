// 通る（定数との比較）
fn f(i: u32) -> u32 { if (i < u32(10)) { i + u32(1) } else { i } }
fn main() -> unit {
    let next = f(u32(9), u32(10));
    let same = f(u32(10), u32(10));
    assert(next == u32(10));
    assert(same == u32(10));
    unit
}
