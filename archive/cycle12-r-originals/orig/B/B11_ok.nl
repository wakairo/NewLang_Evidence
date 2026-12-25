fn first_open(s: span<read,u8>, start: usize) -> u8 {
    if (start < len(s)) { } else { return u8(0); };
    let before = read(element(s, start));
    let at = loop (i = start) {
        if (i < len(s)) {
            if (read(element(s, i)) == u8(0)) { continue(i + usize(1)); } else { break i; }
        } else { return u8(0); }
    };
    let here = read(element(s, at));
    if (here == before) { u8(1) } else { here }
}
