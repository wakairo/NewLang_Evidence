fn merge(left: span<read,i32>, right: span<read,i32>, out: span<write,i32>) -> unit {
    loop (i = usize(0), j = usize(0), k = usize(0)) {
        if (k < len(out)) {
            if (i < len(left) && j < len(right)) {
                let a = read(element(left, i));
                let b = read(element(right, j));
                if (a <= b) {
                    store(element(out, k), a);
                    continue(i + usize(1), j, k + usize(1));
                } else {
                    store(element(out, k), b);
                    continue(i, j + usize(1), k + usize(1));
                }
            } else {
                if (i < len(left)) {
                    store(element(out, k), read(element(left, i)));
                    continue(i + usize(1), j, k + usize(1));
                } else {
                    if (j < len(right)) {
                        store(element(out, k), read(element(right, j)));
                        continue(i, j + usize(1), k + usize(1));
                    } else { break unit; }
                }
            }
        } else { break unit; }
    }
}

fn sort(values: span<write,i32>, work: span<write,i32>) -> unit {
    let n = len(values);
    if (n < usize(2) || len(work) != n) { return unit; } else { };
    let half = n / usize(2);
    let rest = n - half;
    sort(subspan(values, usize(0), half), subspan(work, usize(0), half));
    sort(subspan(values, half, rest), subspan(work, half, rest));
    merge(subspan(values, usize(0), half), subspan(values, half, rest), work);
    copy_elements(values, work);
}

fn sort_all(values: span<write,i32>) -> bool {
    match try_heap_array<i32>(len(values)) {
        None => { false },
        Some(work) => {
            loan_write(work) { |w| sort(values, array_span(w)) };
            release_heap(work);
            true
        },
    }
}

fn is_sorted(values: span<read,i32>) -> bool {
    loop (i = usize(1)) {
        if (i < len(values)) {
            if (read(element(values, i - usize(1))) <= read(element(values, i))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn main() -> unit {
    let data = Array<i32,11>{i32(5), i32(-3), i32(99), i32(0), i32(5), i32(-40), i32(17), i32(2), i32(63), i32(1), i32(-3)};
    let before = loan_read(data) { |r| is_sorted(array_span(r)) };
    assert(!before);
    let done = loan_write(data) { |w| sort_all(array_span(w)) };
    assert(done);
    let after = loan_read(data) { |r| is_sorted(array_span(r)) };
    assert(after);
    let first = loan_read(data) { |r| read(element(array_span(r), usize(0))) };
    let last = loan_read(data) { |r| read(element(array_span(r), usize(10))) };
    assert(first == i32(-40) && last == i32(99));
}
