struct Range { low: i32, high: i32 }

fn range_of(values: span<read,i32>) -> Option<Range> {
    if (len(values) == usize(0)) {
        return Option<Range>::None;
    } else { };
    let first = read(element(values, usize(0)));
    loop (i = usize(1), low = first, high = first) {
        if (i < len(values)) {
            let v = read(element(values, i));
            continue(i + usize(1), if (v < low) { v } else { low }, if (v > high) { v } else { high });
        } else {
            break Option<Range>::Some(Range { low: low, high: high });
        }
    }
}

fn average(values: span<read,i32>) -> Option<i32> {
    let n = len(values);
    if (n == usize(0) || n > usize(1000000)) {
        return Option<i32>::None;
    } else { };
    let sum = loop (i = usize(0), sum = i64(0)) {
        if (i < n) {
            let v = i64(read(element(values, i)));
            if (sum > i64(4000000000000000) || sum < i64(-4000000000000000)) {
                return Option<i32>::None;
            } else { };
            continue(i + usize(1), sum + v);
        } else {
            break sum;
        }
    };
    let mean = sum / i64(n);
    if (mean >= i64(-2147483648) && mean <= i64(2147483647)) {
        Option<i32>::Some(i32(mean))
    } else {
        Option<i32>::None
    }
}

fn bump(slot: ref<write,u32>) -> unit {
    let old = read(slot);
    if (old < u32(4294967295)) { store(slot, old + u32(1)) } else { }
}

fn count_bins(values: span<read,i32>, start: i32, width: u32, bins: span<write,u32>) -> usize {
    if (width == u32(0)) {
        return usize(0);
    } else { };
    loop (i = usize(0), outside = usize(0)) {
        if (i < len(values)) {
            let offset = i64(read(element(values, i))) - i64(start);
            if (offset < i64(0)) {
                continue(i + usize(1), outside + usize(1));
            } else { };
            let bin = usize(offset / i64(width));
            if (bin < len(bins)) {
                bump(element(bins, bin));
                continue(i + usize(1), outside);
            } else {
                continue(i + usize(1), outside + usize(1));
            }
        } else {
            break outside;
        }
    }
}

fn main() -> unit {
    let values = Array<i32,8>{i32(-5), i32(12), i32(7), i32(30), i32(18), i32(-20), i32(3), i32(9)};
    let bins = Array<u32,3>{u32(0), u32(0), u32(0)};
    match loan_read(values) { |r| range_of(array_span(r)) } {
        None => { assert(false) },
        Some(range) => {
            assert(range@low == i32(-20));
            assert(range@high == i32(30));
        },
    };
    match loan_read(values) { |r| average(array_span(r)) } {
        None => { assert(false) },
        Some(mean) => { assert(mean == i32(6)) },
    };
    let outside = loan_read(values) { |r|
        loan_write(bins) { |w| count_bins(array_span(r), i32(-10), u32(10), array_span(w)) }
    };
    assert(outside == usize(2));
    let a = loan_read(bins) { |r| read(element(array_span(r), usize(0))) };
    let b = loan_read(bins) { |r| read(element(array_span(r), usize(1))) };
    let c = loan_read(bins) { |r| read(element(array_span(r), usize(2))) };
    assert(a == u32(1));
    assert(b == u32(3));
    assert(c == u32(2));
}
