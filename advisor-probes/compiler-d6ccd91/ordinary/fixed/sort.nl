struct Item { key: u32, id: u32 }
fn less(a: Item, b: Item) -> bool { a@key < b@key || { a@key == b@key && a@id < b@id } }
export(c) fn sort_keys(nonnull keys: span<write,u32>) -> unit {
    loop (i = usize(1)) {
        if (i >= len(keys)) { return unit; } else { unit };
        let v = read(element(keys, i));
        let at = loop (j = i) {
            if (j == usize(0)) { break j; } else { unit };
            let before = j - usize(1);
            if (before >= len(keys) || j >= len(keys)) { break j; } else { unit };
            let x = read(element(keys, before));
            if (x <= v) { break j; } else { unit };
            store(element(keys, j), x);
            continue(before);
        };
        if (at < len(keys)) { store(element(keys, at), v); } else { unit };
        continue(i + usize(1));
    }
}
// The first place whose key is not less than k.
export(c) fn lower(nonnull keys: span<read,u32>, k: u32) -> usize {
    loop (lo = usize(0), hi = len(keys)) {
        if (lo >= hi || hi > len(keys)) { return lo; } else { unit };
        let half = { hi - lo } / usize(2);
        let mid = lo + half;
        if (read(element(keys, mid)) < k) { continue(mid + usize(1), hi); } else { continue(lo, mid); }
    }
}
export(c) fn smallest(nonnull keys: span<read,u32>) -> i64 {
    if (len(keys) == usize(0)) { return i64(-1); } else { unit };
    loop (i = usize(1), best = Item { key: read(element(keys, usize(0))), id: u32(0) }) {
        if (i >= len(keys) || i > usize(4294967295)) { return i64(best@id); } else { unit };
        let it = Item { key: read(element(keys, i)), id: u32(i) };
        continue(i + usize(1), if (less(it, best)) { it } else { best });
    }
}
