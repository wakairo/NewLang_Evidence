// Quick sort.
fn exchange(a: span<write,i32>, i: usize, j: usize) -> unit {
    if (i >= len(a) || j >= len(a)) { return unit; } else { unit };
    let x = read(element(a, i));
    store(element(a, i), read(element(a, j)));
    store(element(a, j), x);
}
export(c) fn quick_sort(nonnull a: span<write,i32>) -> unit {
    if (len(a) < usize(2)) { return unit; } else { unit };
    let last = len(a) - usize(1);
    exchange(a, len(a) / usize(2), last);
    let pivot = read(element(a, last));
    let middle = loop (i = usize(0), smaller = usize(0)) {
        if (i >= last || smaller >= last) { break smaller; } else { unit };
        if (read(element(a, i)) < pivot) {
            exchange(a, i, smaller);
            continue(i + usize(1), smaller + usize(1));
        } else { continue(i + usize(1), smaller); }
    };
    if (middle >= len(a)) { return unit; } else { unit };
    exchange(a, middle, last);
    quick_sort(subspan(a, usize(0), middle));
    let after = middle + usize(1);
    quick_sort(subspan(a, after, len(a) - after))
}
