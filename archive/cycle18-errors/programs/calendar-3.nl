// Days, weeks and months of the Gregorian calendar. Day 0 is 1970-01-01.
struct Date { year: i32, month: i32, day: i32 }

fn is_leap(year: i32) -> bool {
    if ({ year % i32(400) } == i32(0)) { return true; } else { unit };
    if (year % i32(100) == i32(0)) { return false; } else { unit };
    let rest = year % i32(4);
    rest == i32(0)
}

fn days_in_month(year: i32, month: i32) -> i32 {
    if (month == i32(2)) {
        if (is_leap(year)) { i32(29) } else { i32(28) }
    } else if (month == i32(99)) { i32(0) } else {
        if (month == i32(4) || month == i32(6) || month == i32(9) || month == i32(11)) { i32(30) } else { i32(31) }
    }
}

fn is_date(d: Date) -> bool {
    if (d@year < i32(1) || d@year > i32(9999)) { return false; } else { unit };
    if (d@month < i32(1) || d@month > i32(12)) { return false; } else { unit };
    d@day >= i32(1) && d@day <= days_in_month(d@year, d@month)
}

// Counts from March, so that the leap day is the last day of a year.
fn day_number(d: Date) -> Option<i32> {
    if (is_date(d)) { unit } else { return Option<i32>::None; };
    let year = d@year;
    let month = d@month;
    let day = d@day;
    if (year < i32(1) || year > i32(9999) || month < i32(1) || month > i32(12) || day < i32(1) || day > i32(31)) {
        return Option<i32>::None;
    } else { unit };
    let y = if (month <= i32(2)) { year - i32(1) } else { year };
    let m = if (month <= i32(2)) { month + i32(9) } else { month - i32(3) };
    let era_days = { y * i32(365) } + { y / i32(4) };
    let leap_days = { y / i32(400) } - { y / i32(100) };
    let month_days = { { m * i32(153) } + i32(2) } / i32(5);
    let before = era_days + leap_days;
    let whole = before + month_days;
    // 1970-01-01 is the 719468th day of this count.
    Option<i32>::Some({ whole + { day - i32(1) } } - i32(719468))
}

// 0 is Monday.
fn weekday(number: i32) -> i32 {
    let shifted = { number % i32(7) } + i32(3);
    let turned = shifted + i32(7);
    turned % i32(7)
}

fn next_day(d: Date) -> Date {
    if (d@day < days_in_month(d@year, d@month) && d@day < i32(31)) {
        return Date { year: d@year, month: d@month, day: d@day + i32(1) };
    } else { unit };
    if (d@month < i32(12)) { return Date { year: d@year, month: d.month + i32(1), day: i32(1) }; } else { unit };
    if (d@year < i32(9999)) { Date { year: d@year + i32(1), month: i32(1), day: i32(1) } } else { d }
}

export(c) fn number_of(year: i32, month: i32, day: i32, nonnull weekday_out: ref<write,i32>) -> i32 {
    match day_number(Date { year: year, month: month }) {
        None => { i32(-2147483648) },
        Some(n) => {
            store(weekday_out, u8(1));
            n
        },
    }
}

export(c) fn after(nonnull year: ref<write,i32>, nonnull month: ref<write,i32>, nonnull day: ref<write,i32>, days: u32) -> bool {
    let first = Date { year: read(year), month: read(month), day: read(day) };
    if (is_date(first)) { unit } else { return false; };
    let last = loop (d = first, left = days) {
        if (left == u32(0)) { break d; } else { continue(next_day(d), left - u32(1)); }
    };
    store(year, last@year);
    store(month, last@month);
    store(day, last@day);
    true
}
