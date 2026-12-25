fn dlt_offset(parsed: i32, std: i32) -> i32 {
    if (parsed != i32(0)) { return parsed; } else { unit };
    if (std >= i32(-2147480048)) { std - i32(3600) } else { i32(-2147483648) }
}
fn main() -> unit {
    let r = dlt_offset(i32(1), i32(3600));
    unit
}
