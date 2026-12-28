struct Found { first: usize, last: usize }

fn lower_bound(values: span<read,i32>, key: i32) -> usize {
    loop (low = usize(0), high = len(values)) {
        if (low < high && high <= len(values)) {
            let middle = low + { high - low } / usize(2);
            assert(middle < len(values));
            if (read(element(values, middle)) < key) {
                continue(middle + usize(1), high);
            } else {
                continue(low, middle);
            }
        } else { break low; }
    }
}

fn equal_range(values: span<read,i32>, key: i32) -> Option<Found> {
    let first = lower_bound(values, key);
    if (first < len(values)) {
        if (read(element(values, first)) == key) {
            let end = if (key == i32(2147483647)) { len(values) } else { lower_bound(values, key + i32(1)) };
            assert(end > first);
            Option<Found>::Some(Found { first: first, last: end - usize(1) })
        } else { Option<Found>::None }
    } else { Option<Found>::None }
}

fn is_range(found: Option<Found>, first: usize, last: usize) -> bool {
    match found {
        None => { false },
        Some(f) => { f@first == first && f@last == last },
    }
}

fn main() -> unit {
    let data = Array<i32,8>{i32(-9), i32(2), i32(2), i32(2), i32(5), i32(8), i32(8), i32(2147483647)};
    let twos = loan_read(data) { |r| is_range(equal_range(array_span(r), i32(2)), usize(1), usize(3)) };
    assert(twos);
    let eights = loan_read(data) { |r| is_range(equal_range(array_span(r), i32(8)), usize(5), usize(6)) };
    assert(eights);
    let top = loan_read(data) { |r| is_range(equal_range(array_span(r), i32(2147483647)), usize(7), usize(7)) };
    assert(top);
    let missing = loan_read(data) { |r|
        match equal_range(array_span(r), i32(3)) { None => { true }, Some(f) => { false }, }
    };
    assert(missing);
}
