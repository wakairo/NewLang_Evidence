fn dst(parsed: Option<i32>, std: i32) -> i32 {
    match parsed { Some(v) => { v }, None => { if (std > i32(-100000)) { std - i32(3600) } else { i32(0) } }, }
}
fn main() -> unit { unit }
