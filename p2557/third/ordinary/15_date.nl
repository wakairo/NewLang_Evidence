struct Date { year: u32, month: u32, day: u32 }
fn leap(y: u32) -> bool {
    let four = y % u32(4);
    let hundred = y % u32(100);
    let all = y % u32(400);
    { four == u32(0) && hundred != u32(0) } || all == u32(0)
}
fn days_in(y: u32, m: u32) -> u32 {
    if (m == u32(2)) { if (leap(y)) { u32(29) } else { u32(28) } } else {
        if (m == u32(4) || m == u32(6) || m == u32(9) || m == u32(11)) { u32(30) } else { u32(31) }
    }
}
fn valid(d: Date) -> bool {
    if (d@year < u32(1) || d@year > u32(9999) || d@month < u32(1) || d@month > u32(12)) { return false; } else { unit };
    d@day >= u32(1) && d@day <= days_in(d@year, d@month)
}
fn tomorrow(d: Date) -> Option<Date> {
    if (valid(d)) { unit } else { return Option<Date>::None; };
    if (d@day < days_in(d@year, d@month)) { return Option<Date>::Some(Date { year: d@year, month: d@month, day: d@day + u32(1) }); } else { unit };
    if (d@year > u32(9999)) { return Option<Date>::None; } else { unit };
    if (d@month < u32(12)) { return Option<Date>::Some(Date { year: d@year, month: d@month + u32(1), day: u32(1) }); } else { unit };
    Option<Date>::Some(Date { year: d@year + u32(1), month: u32(1), day: u32(1) })
}
fn main() -> unit {
    match tomorrow(Date { year: u32(2024), month: u32(2), day: u32(28) }) {
        None => { assert(false); },
        Some(t) => { let day = t@day; assert(day == u32(29)); },
    }
}
