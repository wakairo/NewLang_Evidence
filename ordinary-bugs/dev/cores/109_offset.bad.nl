fn dst(parsed: Option<i32>, std: i32) -> i32 {
    if (parsed == i32(0)) { if (std > i32(-100000)) { std - i32(3600) } else { i32(0) } } else { parsed }
}
fn main() -> unit { unit }
