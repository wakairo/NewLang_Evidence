export(c) fn ring_push(nonnull buf: span<write,u8>, nonnull head: ref<read,usize>, nonnull count: ref<write,usize>, x: u8) -> bool {
    let h = read(head);
    let n = read(count);
    if (h < len(buf)) { } else { return false; };
    if (n < len(buf)) { } else { return false; };
    let room = len(buf) - h;
    if (n < room) {
        let at = h + n;
        if (at < len(buf)) { } else { return false; };
        store(element(buf, at), x);
    } else {
        store(element(buf, n - room), x);
    };
    store(count, n + usize(1));
    true
}

export(c) fn ring_pop(nonnull buf: span<read,u8>, nonnull head: ref<write,usize>, nonnull count: ref<write,usize>, nonnull out: ref<write,u8>) -> bool {
    let h = read(head);
    let n = read(count);
    if (h < len(buf)) { } else { return false; };
    if (n == usize(0)) { return false; } else { };
    if (n > len(buf)) { return false; } else { };
    store(out, read(element(buf, h)));
    let next = h + usize(1);
    if (next == len(buf)) { store(head, usize(0)); } else { store(head, next); };
    store(count, n - usize(1));
    true
}
