fn count_one(cell: ref<write,u32>) -> bool {
    let old = read(cell);
    if (old == u32(4294967295)) { return false; } else { };
    store(cell, old + u32(1));
    true
}
fn tally(data: span<read,u8>, counts: ref<write,Array<u32,256>>) -> bool {
    let n = len(data);
    loop (left = n) {
        if (left == usize(0) || left > n) { return true; } else { };
        let b = read(element(data, n - left));
        if (!count_one(element(array_span(counts), usize(b)))) { return false; } else { };
        continue(left - usize(1));
    }
}
