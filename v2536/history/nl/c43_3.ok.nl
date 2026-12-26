// b4bb9204（2019）の形：空きが4より多い時だけ書き、名前には空き−2を渡す
fn put(out: span<write,u8>, at: usize, s: span<read,u8>, size: usize) -> usize {
    let n = len(out);
    if (at > n) { return at; } else { unit };
    let room = n - at;
    loop (i = usize(0)) {
        if (i < len(s) && i < size) {
            if (i < room) { store(element(out, at + i), read(element(s, i))); continue(i + usize(1)); } else { return at + i; }
        } else { return at + i; }
    }
}
export(c) fn add_backend(nonnull out: span<write,u8>, at: usize, nonnull cstr name: span<read,u8>, paren: bool) -> usize {
    let n = len(out);
    if (n < usize(4)) { return at; } else { unit };
    let end = n - usize(4);
    if (at >= end) { return at; } else { unit };
    let a = if (at > usize(0)) { store(element(out, at), u8(32)); at + usize(1) } else { at };
    let b = if (paren) { store(element(out, a), u8(40)); a + usize(1) } else { a };
    let left = n - b;
    let c = put(out, b, name, left - usize(2));
    assert(c < n);
    let d = if (paren) { store(element(out, c), u8(41)); c + usize(1) } else { c };
    assert(d < n);
    store(element(out, d), u8(0));
    d
}
