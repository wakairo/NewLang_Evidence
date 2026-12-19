// INTEGER-ARITHMETIC-PRECISION（count(n) 型のループ）
fn count(n: u32) -> u32 {
    loop (i = u32(0)) {
        if (i < n) { continue(i + u32(1)); } else { break i; }
    }
}

fn main() -> unit {
    let value = count(u32(5));
    assert(value == u32(5));
    unit
}
