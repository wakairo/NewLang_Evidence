export(c) fn dlt_offset(parsed: Option<i32>, std: i32) -> i32 {
    match parsed { Some(v) => { return v; }, None => { unit }, };
    if (std >= i32(-2147480048)) { std - i32(3600) } else { i32(-2147483648) }
}
