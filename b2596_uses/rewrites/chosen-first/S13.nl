fn home_of(key: u32, size: usize) -> usize {
    if (size == usize(0)) { return usize(0); } else { };
    let wide = u64(key) * u64(2654435761);
    let low = wide % u64(4294967296);
    usize(low) % size
}
fn put(table: ref<write,Table>, key: u32, value: u32) -> bool {
    let old = find_key(array_span(table@slots), key);
    let fresh = match old { None => { true }, Some(x) => { false }, };
    let found = match old { None => { find_free(array_span(table@slots), key) }, Some(x) => { Option<usize>::Some(x) }, };
    let at = match found { None => { return false; }, Some(x) => { x }, };
    let slots = array_span(table@slots);
    if (at >= len(slots)) { return false; } else { };
    if (fresh) {
        let used = read(table@used);
        if (used >= len(slots)) { return false; } else { };
        store(table@used, used + usize(1));
    } else { };
    store(element(slots, at), Slot { state: full_state(), key: key, value: value });
    true
}
