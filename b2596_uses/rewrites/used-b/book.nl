fn least(a: usize, b: usize) -> usize {
    let over = if (a > b) { a - b } else { usize(0) };
    a - over
}
fn least_u64(a: u64, b: u64) -> u64 {
    let over = if (a > b) { a - b } else { u64(0) };
    a - over
}
fn short_of_31(m: u64) -> u64 {
    if (m == u64(2)) { u64(3) } else { if (m == u64(4) || m == u64(6) || m == u64(9) || m == u64(11)) { u64(1) } else { u64(0) } } 
}
fn days_in_month(y: u64, m: u64) -> u64 {
    let days = u64(31) - short_of_31(m);
    if (m == u64(2) && is_leap(y)) { days + u64(1) } else { days }
}
