fn days_in_month(year: u32, month: u32) -> u32 {
    if (month == u32(0) || month > u32(12)) { return u32(31); } else { };
    let odd = { month + month / u32(8) } % u32(2);
    if (month != u32(2)) { return u32(30) + odd; } else { };
    u32(28) + if (is_leap(year)) { u32(1) } else { u32(0) }
}
fn date_from_number(n: u32) -> Option<Date> {
    if (n == u32(0)) { return Option<Date>::None; } else { };
    let cycles = { n - u32(1) } / u32(146097);
    if (cycles >= u32(25)) { return Option<Date>::None; } else { };
    let first = u32(1) + cycles * u32(400);
    let day = { n - u32(1) } % u32(146097) + u32(1);
    loop (year = first, rest = day) {
        if (year > u32(9999)) { return Option<Date>::None; } else { };
        let size = if (is_leap(year)) { u32(366) } else { u32(365) };
        if (rest > size) { continue(year + u32(1), rest - size); } else { return split_year(year, rest); }
    }
}
