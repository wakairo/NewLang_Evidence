// INTEGER-ARITHMETIC-PRECISION（u8 の引数を広げても同じ）
fn count(n: u8) -> u32 {
    loop (i = u32(0)) {
        if (i < u32(n)) { continue(i + u32(1)); } else { break i; }
    }
}

fn main() -> unit {
    let value = count(u8(255));
    assert(value == u32(255));
    unit
}
