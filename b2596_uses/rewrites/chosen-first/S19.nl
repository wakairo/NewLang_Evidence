fn gather(items: span<write,u32>, from: usize, pivot: u32, equal_too: bool) -> usize {
    let n = len(items);
    loop (at = from, low = from) {
        if (at >= n) { break low; } else { };
        assert(low <= at);
        let x = read(element(items, at));
        if (x < pivot || equal_too && x == pivot) {
            swap(element(items, low), element(items, at));
            continue(at + usize(1), low + usize(1));
        } else { continue(at + usize(1), low); }
    }
}
fn partition(items: span<write,u32>, pivot: u32) -> Bands {
    let smaller = gather(items, usize(0), pivot, false);
    let not_larger = gather(items, smaller, pivot, true);
    Bands { smaller: smaller, not_larger: not_larger }
}
fn select(items: span<write,u32>, k: usize) -> Option<u32> {
    if (k >= len(items)) { return Option<u32>::None; } else { };
    loop (from = usize(0), to = len(items)) {
        if (from > k || k >= to || to > len(items)) { return Option<u32>::None; } else { };
        let part = subspan(items, from, to - from);
        let pivot = read(element(part, len(part) / usize(2)));
        let Bands { smaller, not_larger } = partition(part, pivot);
        let rank = k - from;
        if (rank < smaller) {
            if (smaller > to - from) { return Option<u32>::None; } else { };
            continue(from, from + smaller);
        } else { };
        if (rank < not_larger) { return Option<u32>::Some(pivot); } else { };
        if (not_larger > to - from) { return Option<u32>::None; } else { };
        continue(from + not_larger, to);
    }
}
