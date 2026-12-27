fn lower_bound(values: span<read,u32>, x: u32) -> usize {
    loop (lo = usize(0), hi = len(values)) {
        if (lo < hi && hi <= len(values)) {
            let mid = lo + { hi - lo } / usize(2);
            if (read(element(values, mid)) < x) {
                continue(mid + usize(1), hi);
            } else {
                continue(lo, mid);
            }
        } else {
            break lo;
        }
    }
}

fn upper_bound(values: span<read,u32>, x: u32) -> usize {
    loop (lo = usize(0), hi = len(values)) {
        if (lo < hi && hi <= len(values)) {
            let mid = lo + { hi - lo } / usize(2);
            if (read(element(values, mid)) <= x) {
                continue(mid + usize(1), hi);
            } else {
                continue(lo, mid);
            }
        } else {
            break lo;
        }
    }
}

fn unique(values: span<write,u32>) -> usize {
    if (len(values) == usize(0)) {
        return usize(0);
    } else { };
    loop (i = usize(1), kept = usize(1)) {
        if (i < len(values)) {
            let v = read(element(values, i));
            if (v == read(element(values, kept - usize(1)))) {
                continue(i + usize(1), kept);
            } else {
                store(element(values, kept), v);
                continue(i + usize(1), kept + usize(1));
            }
        } else {
            break kept;
        }
    }
}

fn main() -> unit {
    let values = Array<u32,10>{u32(2), u32(4), u32(4), u32(4), u32(7), u32(9), u32(9), u32(12), u32(15), u32(15)};
    let first_four = loan_read(values) { |r| lower_bound(array_span(r), u32(4)) };
    let after_four = loan_read(values) { |r| upper_bound(array_span(r), u32(4)) };
    let past_end = loan_read(values) { |r| lower_bound(array_span(r), u32(16)) };
    let kept = loan_write(values) { |w| unique(array_span(w)) };
    assert(first_four == usize(1));
    assert(after_four == usize(4));
    assert(past_end == usize(10));
    assert(kept == usize(6));
    let last = loan_read(values) { |r| read(element(array_span(r), usize(5))) };
    assert(last == u32(15));
}
