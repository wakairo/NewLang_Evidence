fn parse(ok: bool) -> Option<i32> { if (ok) { Option<i32>::Some(i32(5)) } else { Option<i32>::None } }
fn dlt(ok: bool, std: i32) -> i32 { parse(ok); std }
fn main() -> unit { let r = dlt(true, i32(3600)); unit }
