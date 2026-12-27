// Joins the closed intervals that touch or overlap. Works in the place of the input.
struct Interval { from: i64, to: i64 }

fn get(ends: span<read,i64>, k: usize) -> Interval {
    if (k < { len(ends) / usize(2) }) {
        let i = k * usize(2);
        Interval { from: read(element(ends, i)), to: read(element(ends, i + usize(1))) }
    } else { Interval { from: i64(0), to: i64(0) } }
}
fn put(ends: span<write,i64>, k: usize, x: Interval) -> unit {
    if (k < { len(ends) / usize(2) }) {
        let i = k * usize(2);
        store(element(ends, i), x@from);
        store(element(ends, i + usize(1)), x@to);
    } else { unit }
}

fn exchange(ends: span<write,i64>, a: usize, b: usize) -> unit {
    let x = get(ends, a);
    put(ends, a, get(ends, b));
    put(ends, b, x)
}

// The interval that begins first, from the place start on.
fn first_from(ends: span<read,i64>, start: usize, count: usize) -> usize {
    loop (j = start, best = start) {
        if (j >= count) { return best; } else { unit };
        let x = get(ends, j);
        let y = get(ends, best);
        continue(j + usize(1), if (x@from < y@from) { j } else { best });
    }
}

// Selection sort by the first end.
fn sort(ends: span<write,i64>, count: usize) -> unit {
    loop (i = usize(0)) {
        if (i >= count) { return unit; } else { unit };
        exchange(ends, i, first_from(ends, i, count));
        continue(i + usize(1));
    }
}

fn largest(a: i64, b: i64) -> i64 { if (a > b) { a } else { b } }

// Is there no number between a and b?
fn joins(a: Interval, b: Interval) -> bool {
    if (b@from <= a@to) { return true; } else { unit };
    if (a@to == i64(9223372036854775807)) { return true; } else { unit };
    let after = a@to + i64(1);
    after == b@from
}

// The number of intervals that are left, at the front. None if one has its ends turned
// around, or if there is an end too many.
fn merge(ends: span<write,i64>) -> Option<usize> {
    if ({ len(ends) % usize(2) } != usize(0)) { return Option<usize>::None; } else { unit };
    let count = len(ends) / usize(2);
    let good = loop (k = usize(0)) {
        if (k >= count) { break true; } else { unit };
        let x = get(ends, k);
        if (x@from <= x@to) { continue(k + usize(1)); } else { break false; }
    };
    if (good) { unit } else { return Option<usize>::None; };
    if (count == usize(0)) { return Option<usize>::Some(usize(0)); } else { unit };
    sort(ends, count);
    loop (k = usize(1), last = usize(0)) {
        if (k >= count) { return Option<usize>::Some(last + usize(1)); } else { unit };
        let current = get(ends, last);
        let x = get(ends, k);
        if (joins(current, x)) {
            put(ends, last, Interval { from: current@from, to: largest(current@to, x@to) });
            continue(k + usize(1), last);
        } else {
            assert(last < count);
            put(ends, last + usize(1), x);
            continue(k + usize(1), last + usize(1));
        }
    }
}

export(c) fn merge_intervals(nonnull ends: span<write,i64>) -> i64 {
    match merge(ends) {
        None => { i64(-1) },
        Some(n) => { if (n <= usize(9223372036854775807)) { i64(n) } else { i64(-1) } },
    }
}
