unchecked extern(c, log_stats) fn report(median: i32, low: i32, high: i32) -> bool;

sum Work { Ready(HeapArray<i32>), Nothing, }

fn copy_in(from: span<read,i32>) -> Work {
    match try_heap_array<i32>(len(from)) {
        None => { Work::Nothing },
        Some(d) => {
            let same = loan_write(d) { |w|
                let to = array_span(w);
                if (len(to) == len(from)) {
                    copy_elements(to, from);
                    true
                } else { false }
            };
            if (same) { Work::Ready(d) } else {
                release_heap(d);
                Work::Nothing
            }
        },
    }
}

fn sink_down(s: span<write,i32>, start: usize) -> unit {
    loop (i = start) {
        if (i > usize(0) && i < len(s)) {
            let j = i - usize(1);
            let a = read(element(s, j));
            let b = read(element(s, i));
            if (b < a) {
                store(element(s, j), b);
                store(element(s, i), a);
                continue(j);
            } else { return unit; }
        } else { return unit; }
    }
}

fn sort(s: span<write,i32>) -> unit {
    loop (i = usize(1)) {
        if (i < len(s)) {
            sink_down(s, i);
            continue(i + usize(1));
        } else { return unit; }
    }
}

export(c) fn sample_stats(nonnull v: span<read,i32>) -> i32 {
    if (len(v) == usize(0)) { return i32(-1); } else { };
    let d = match copy_in(v) {
        Nothing => { return i32(-2); },
        Ready(x) => { x },
    };
    loan_write(d) { |w| sort(array_span(w)) };
    let ok = loan_read(d) { |r|
        let s = array_span(r);
        let n = len(s);
        if (n > usize(0)) {
            let mid = n / usize(2);
            let last = n - usize(1);
            if (mid < n) { report(read(element(s, mid)), read(element(s, usize(0))), read(element(s, last))) } else { false }
        } else { false }
    };
    release_heap(d);
    if (ok) { i32(0) } else { i32(-3) }
}
