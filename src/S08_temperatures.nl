struct Summary { low: i32, high: i32, mean: i32, above: usize }

fn total(values: span<read,i32>) -> i64 {
    loop (i = usize(0), sum = i64(0)) {
        if (i < len(values)) {
            assert(sum > i64(-4000000000000000000) && sum < i64(4000000000000000000));
            continue(i + usize(1), sum + i64(read(element(values, i))));
        } else { break sum; }
    }
}

fn count_above(values: span<read,i32>, limit: i32) -> usize {
    loop (i = usize(0), count = usize(0)) {
        if (i < len(values)) {
            assert(count <= i);
            if (read(element(values, i)) > limit) {
                continue(i + usize(1), count + usize(1));
            } else {
                continue(i + usize(1), count);
            }
        } else { break count; }
    }
}

fn summarize(values: span<read,i32>) -> Option<Summary> {
    let n = len(values);
    if (n == usize(0) || n > usize(1000000)) { return Option<Summary>::None; } else { };
    let first = read(element(values, usize(0)));
    let mean = total(values) / i64(n);
    assert(mean >= i64(-2147483648) && mean <= i64(2147483647));
    let above = count_above(values, i32(mean));
    loop (i = usize(1), low = first, high = first) {
        if (i < n) {
            let v = read(element(values, i));
            let next_low = if (v < low) { v } else { low };
            let next_high = if (v > high) { v } else { high };
            continue(i + usize(1), next_low, next_high);
        } else {
            break Option<Summary>::Some(Summary { low: low, high: high, mean: i32(mean), above: above });
        }
    }
}

fn main() -> unit {
    let week = Array<i32,7>{i32(-35), i32(12), i32(80), i32(-4), i32(151), i32(60), i32(9)};
    let result = loan_read(week) { |r| summarize(array_span(r)) };
    match result {
        None => { assert(false); },
        Some(s) => {
            assert(s@low == i32(-35));
            assert(s@high == i32(151));
            assert(s@mean == i32(39));
            assert(s@above == usize(3));
        },
    };
    let nothing = Array<i32,0>{};
    let empty = loan_read(nothing) { |r|
        match summarize(array_span(r)) { None => { true }, Some(s) => { false }, }
    };
    assert(empty);
}
