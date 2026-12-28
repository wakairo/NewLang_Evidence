fn sift_left(entries: span<write,Entry>, start: usize) -> unit {
    if (start >= len(entries)) { return unit; } else { };
    let moving = read(element(entries, start));
    let place = loop (at = start) {
        if (at == usize(0) || at >= len(entries)) { break at; } else { };
        let before = read(element(entries, at - usize(1)));
        if (!comes_before(moving, before)) { break at; } else { };
        store(element(entries, at), before);
        continue(at - usize(1));
    };
    if (place < len(entries)) { store(element(entries, place), moving) } else { }
}
