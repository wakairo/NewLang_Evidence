fn set_amount(sheet: ref<write,Sheet>, row: usize, cents: i64) -> bool {
    match cell_index(sheet, row, usize(0)) {
        None => { false },
        Some(at) => {
            let cells = array_span(sheet@cells);
            if (at >= len(cells)) { return false; } else { };
            let target = element(cells, at);
            store(target, Cell {
                kind: kind_number(),
                number: cents,
                first_step: usize(0),
                step_count: usize(0),
                error: u8(0),
                waiting: usize(0)
            });
            true
        },
    }
}

fn populate_months(sheet: ref<write,Sheet>, book: ref<read,Book>) -> bool {
    let months = array_span(book@months);
    loop (month = usize(0)) {
        if (month >= usize(12)) { return true; } else { };
        let cents = month_sum(months, month);
        if (cents > u64(9223372036854775807)) { return false; } else { };
        if (!set_amount(sheet, month, i64(cents))) { return false; } else { };
        continue(month + usize(1));
    }
}

fn monthly_total_formula() -> Array<u8,12> {
    Array<u8,12>{
        u8(61), u8(83), u8(85), u8(77), u8(40), u8(65),
        u8(49), u8(58), u8(65), u8(49), u8(50), u8(41)
    }
}

fn apply_monthly_formula(sheet: ref<write,Sheet>) -> Option<i64> {
    let formula = monthly_total_formula();
    let added = loan_read(formula) { |f| enter(sheet, usize(0), usize(1), array_span(f)) };
    if (entered_code(added) != u8(0)) { return Option<i64>::None; } else { };
    if (recalculate(sheet) != usize(0)) { return Option<i64>::None; } else { };
    match value_at(sheet, usize(0), usize(1)) {
        Empty => { Option<i64>::None },
        Failed(_) => { Option<i64>::None },
        Number(total) => { Option<i64>::Some(total) },
    }
}

fn project_months(book: ref<read,Book>) -> Option<i64> {
    match open_sheet(usize(12), usize(2), usize(32)) {
        None => { Option<i64>::None },
        Some(sheet) => {
            let loaded = loan_write(sheet) { |w| populate_months(w, book) };
            let total = if (loaded) {
                loan_write(sheet) { |w| apply_monthly_formula(w) }
            } else { Option<i64>::None };
            close_sheet(sheet);
            total
        },
    }
}

fn main() -> unit {
    let rendered = match open_book(usize(20), usize(400), usize(16)) {
        None => { false },
        Some(book) => {
            let sample = sample_text();
            loan_write(book) { |w| loan_read(sample) { |r| read_all(w, array_span(r)) } };
            let report_matches = loan_read(book) { |r| report_and_check(r) };
            let monthly = loan_read(book) { |r| project_months(r) };
            let total = loan_read(book) { |r| read(r@grand_total) };
            close_book(book);
            match monthly {
                None => { false },
                Some(cents) => {
                    if (cents < i64(0)) { false } else {
                        let shown = u64(cents);
                        report_matches && shown == total && cents == i64(265440)
                    }
                },
            }
        },
    };
    assert(rendered);
}
