fn insert(t: span<write,u8>, used: usize, v: u8) -> bool {
    if (used < len(t)) {
        let at = loop (i = usize(0)) {
            if (i < used) {
                if (read(element(t, i)) > v) { break i; } else { continue(i + usize(1)); }
            } else { break used; }
        };
        if (at <= used) {
            let tail = used - at;
            let next = at + usize(1);
            if (next <= len(t)) {
                let room = len(t) - next;
                if (tail <= room) {
                    copy_elements(subspan(t, next, tail), subspan(t, at, tail));
                    store(element(t, at), v);
                    true
                } else { false }
            } else { false }
        } else { false }
    } else { false }
}
fn search(t: span<read,u8>, v: u8) -> Option<usize> {
    loop (lo = usize(0), hi = len(t)) {
        if (lo < hi) {
            let gap = hi - lo;
            let half = gap / usize(2);
            let mid = lo + half;
            if (mid < len(t) && mid < hi) {
                let m = read(element(t, mid));
                if (m == v) { return Option<usize>::Some(mid); } else {
                    if (m < v) { continue(mid + usize(1), hi); } else { continue(lo, mid); }
                }
            } else { return Option<usize>::None; }
        } else { return Option<usize>::None; }
    }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<u8>(len(s)) {
        None => { usize(4242) },
        Some(d) => {
            let ok = loop (i = usize(0)) {
                if (i < len(s)) {
                    let v = read(element(s, i));
                    let placed = loan_write(d) { |w| insert(array_span(w), i, v) };
                    if (placed) { continue(i + usize(1)); } else { break false; }
                } else { break true; }
            };
            let r = loan_read(d) { |q| search(array_span(q), x) };
            release_heap(d);
            match r {
                None => { if (ok) { usize(90000) } else { usize(1) } },
                Some(at) => { if (ok) { add_cap(usize(100), at) } else { usize(2) } },
            }
        },
    }
}
