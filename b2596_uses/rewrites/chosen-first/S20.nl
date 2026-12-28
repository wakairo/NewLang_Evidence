fn lower_bound(items: span<read,i32>, x: i32) -> usize {
    loop (base = usize(0), size = len(items)) {
        if (size == usize(0)) { return base; } else { };
        assert(base <= len(items) && size <= len(items) - base);
        let half = size / usize(2);
        if (read(element(items, base + half)) >= x) { continue(base, half); } else { };
        continue(base + half + usize(1), size - half - usize(1));
    }
}
