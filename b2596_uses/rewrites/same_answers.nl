// ---- Days. The day of a date is counted from 1 January 1600.
fn is_leap(y: u64) -> bool {
    { y % u64(4) } == u64(0) && { { y % u64(100) } != u64(0) || { y % u64(400) } == u64(0) }
}
fn new_u1_smaller(a: usize, b: usize) -> usize {
    if (b <= a) { return b; } else { };
    a
}
fn smaller(a: usize, b: usize) -> usize {
    if (a < b) { a } else { b }
}
fn new_u2_least(a: usize, b: usize) -> usize {
    let over = if (a > b) { a - b } else { usize(0) };
    a - over
}
fn least(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
fn new_u1_least_u64(a: u64, b: u64) -> u64 {
    if (b <= a) { return b; } else { unit };
    a
}
fn least_u64(a: u64, b: u64) -> u64 { if (a < b) { a } else { b } }
fn short_of_31(m: u64) -> u64 {
    if (m == u64(2)) { u64(3) } else { if (m == u64(4) || m == u64(6) || m == u64(9) || m == u64(11)) { u64(1) } else { u64(0) } } 
}
fn new_u2_days_in_month(y: u64, m: u64) -> u64 {
    let days = u64(31) - short_of_31(m);
    if (m == u64(2) && is_leap(y)) { days + u64(1) } else { days }
}
fn days_in_month(y: u64, m: u64) -> u64 {
    if (m == u64(2)) { return if (is_leap(y)) { u64(29) } else { u64(28) }; } else { unit };
    if (m == u64(4) || m == u64(6) || m == u64(9) || m == u64(11)) { u64(30) } else { u64(31) }
}
fn main() -> unit {
loop (i = usize(0)) { if (i >= usize(2500)) { break unit; } else { unit }; let a = i % usize(50); let b = i / usize(50); let p = new_u1_smaller(a, b); let q = smaller(a, b); assert(p == q); continue(i + usize(1)); };
loop (i = usize(0)) { if (i >= usize(2500)) { break unit; } else { unit }; let a = i % usize(50); let b = i / usize(50); let p = new_u2_least(a, b); let q = least(a, b); assert(p == q); continue(i + usize(1)); };
loop (i = usize(0)) { if (i >= usize(2500)) { break unit; } else { unit }; let a = u64(i % usize(50)); let b = u64(i / usize(50)); let p = new_u1_least_u64(a, b); let q = least_u64(a, b); assert(p == q); continue(i + usize(1)); };
loop (i = u64(0)) { if (i >= u64(6000)) { break unit; } else { unit }; let m = i % u64(15); let y = u64(1600) + i / u64(15); let p = new_u2_days_in_month(y, m); let q = days_in_month(y, m); assert(p == q); continue(i + u64(1)); };
unit
}
