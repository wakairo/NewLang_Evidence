// Insert keys in order into a sorted array: find the place by halves, then move.
fn place(a: span<read,u32>, x: u32) -> usize {
    if (len(a) > usize(9223372036854775807)) { return usize(0); } else { unit };
    loop (lo = usize(0), hi = len(a)) {
        if (lo < hi) {
            let mid = lo + { hi - lo } / usize(2);
            if (read(element(a, mid)) < x) { continue(mid + usize(1), hi); } else { continue(lo, mid); }
        } else { break lo; }
    }
}
export(c) fn insort(nonnull a: span<write,u32>) -> unit {
    loop (n = usize(0)) {
        if (n == len(a)) { return unit; } else { unit };
        let x = read(element(a, n));
        let at = place(subspan(a, usize(0), n), x);
        loop (i = n) {
            if (i <= at) { break unit; } else { unit };
            store(element(a, i), read(element(a, i - usize(1))));
            continue(i - usize(1));
        };
        if (at < len(a)) { store(element(a, at), x); } else { unit };
        continue(n + usize(1));
    }
}
fn main() -> unit { unit }
