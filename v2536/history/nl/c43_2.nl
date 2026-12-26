// 81d318fa（2017）の形：区切りとかっこは、空きを見ずに書く
fn put(out: span<write,u8>, at: usize, s: span<read,u8>, size: usize) -> usize {
    loop (i = usize(0)) {
        if (i < len(s) && i < size) { store(element(out, at + i), read(element(s, i))); continue(i + usize(1)); } else { return at + i; }
    }
}
export(c) fn add_backend(nonnull out: span<write,u8>, at: usize, nonnull cstr name: span<read,u8>, paren: bool) -> usize {
    let a = if (at > usize(0)) { store(element(out, at), u8(32)); at + usize(1) } else { at };
    let b = if (paren) { store(element(out, a), u8(40)); a + usize(1) } else { a };
    let c = put(out, b, name, len(out) - b);
    let d = if (paren) { store(element(out, c), u8(41)); c + usize(1) } else { c };
    store(element(out, d), u8(0));
    d
}
