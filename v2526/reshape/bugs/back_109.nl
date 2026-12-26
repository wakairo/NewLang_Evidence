fn dlt(parsed: Option<i32>, std: i32) -> i32 { if (parsed == i32(0)) { std } else { parsed } }
fn main() -> unit { let r = dlt(Option<i32>::Some(i32(1)), i32(3600)); unit }
