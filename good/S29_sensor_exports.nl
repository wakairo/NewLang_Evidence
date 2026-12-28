fn sum_of(values: span<read,i32>) -> Option<i64> {
    loop (i = usize(0), sum = i64(0)) {
        if (i < len(values)) {
            if (sum < i64(-9000000000000000000) || sum > i64(9000000000000000000)) {
                break Option<i64>::None;
            } else {
                continue(i + usize(1), sum + i64(read(element(values, i))));
            }
        } else { break Option<i64>::Some(sum); }
    }
}

export(c) fn sensor_sum(nonnull values: span<read,i32>, nonnull out: ref<write,i64>) -> bool {
    match sum_of(values) {
        None => { false },
        Some(total) => { store(out, total); true },
    }
}

export(c) fn sensor_mean(values: Option<span<read,i32>>, missing: i32) -> i32 {
    match values {
        None => { missing },
        Some(all) => {
            let n = len(all);
            if (n == usize(0) || n > usize(1000000000)) { return missing; } else { };
            match sum_of(all) {
                None => { missing },
                Some(total) => {
                    let mean = total / i64(n);
                    if (mean >= i64(-2147483648) && mean <= i64(2147483647)) { i32(mean) } else { missing }
                },
            }
        },
    }
}

export(c) fn sensor_clamp(nonnull values: span<write,i32>, low: i32, high: i32) -> usize {
    loop (i = usize(0), changed = usize(0)) {
        if (i < len(values)) {
            let place = element(values, i);
            let v = read(place);
            let next = if (v < low) { low } else { if (v > high) { high } else { v } };
            store(place, next);
            assert(changed <= i);
            if (next == v) { continue(i + usize(1), changed); } else { continue(i + usize(1), changed + usize(1)); }
        } else { break changed; }
    }
}

export(c) fn sensor_label_size(cstr label: Option<span<read,u8>>) -> usize {
    match label { None => { usize(0) }, Some(text) => { len(text) }, }
}
