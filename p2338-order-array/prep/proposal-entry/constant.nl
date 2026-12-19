// 通る（定数との比較）
fn f(i: u32) -> u32 { if (i < u32(10)) { i + u32(1) } else { i } }

fn main() -> unit {
    let value = f(u32(9));
    assert(value == u32(10));
    unit
}
