fn sift_down(heap: span<write,u32>, start: usize) -> unit {
    let n = len(heap);
    if (start >= n) { return unit; } else { };
    let moving = read(element(heap, start));
    let place = loop (at = start) {
        if (at >= n / usize(2)) { break at; } else { };
        let left = at * usize(2) + usize(1);
        let a = read(element(heap, left));
        let right = left + usize(1);
        let b = if (right < n) { read(element(heap, right)) } else { a };
        let child = if (a < b) { right } else { left };
        let big = if (a < b) { b } else { a };
        if (moving >= big) { break at; } else { };
        store(element(heap, at), big);
        continue(child);
    };
    if (place < n) { store(element(heap, place), moving) } else { }
}
