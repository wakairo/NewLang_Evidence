// The same function with a length beside each pointer. Every access is proved or
// checked. The C caller now has to say how long both places are.
fn at_or_0(s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, i)) } else { u8(0) } }
fn skip_spaces(s: span<read,u8>, from: usize) -> usize {
    loop (p = from) {
        if (p < len(s)) { if (read(element(s, p)) == u8(32)) { continue(p + usize(1)); } else { return p; } } else { return p; }
    }
}
fn skip_word(s: span<read,u8>, from: usize) -> usize {
    loop (p = from) {
        if (p < len(s)) {
            let c = read(element(s, p));
            if (c != u8(0) && c != u8(32)) { continue(p + usize(1)); } else { return p; }
        } else { return p; }
    }
}
fn put(to: span<write,u8>, at: usize, c: u8) -> usize {
    let n = len(to);
    assert(at < n);
    store(element(to, at), c);
    at + usize(1)
}
fn copy_word(to: span<write,u8>, out: usize, s: span<read,u8>, from: usize, end: usize) -> usize {
    loop (o = out, p = from) {
        if (p < end) { continue(put(to, o, at_or_0(s, p)), p + usize(1)); } else { return o; }
    }
}
fn count_word(count: ref<write,u32>, longest: ref<write,u32>, size: usize) -> unit {
    let n = read(count);
    assert(n < u32(4294967295));
    store(count, n + u32(1));
    assert(size <= usize(4294967295));
    let s = u32(size);
    if (s > read(longest)) { store(longest, s) } else { unit }
}
export(c) fn squeeze_sp(nonnull to: span<write,u8>, nonnull s: span<read,u8>, nonnull count: ref<write,u32>, nonnull longest: ref<write,u32>) -> usize {
    loop (out = usize(0), p = usize(0)) {
        if (at_or_0(s, p) != u8(0)) {
            let start = skip_spaces(s, p);
            let end = skip_word(s, start);
            if (end > start) {
                let o = copy_word(to, out, s, start, end);
                count_word(count, longest, end - start);
                continue(put(to, o, u8(32)), end);
            } else { continue(out, end); }
        } else {
            let z = put(to, out, u8(0));
            return out;
        }
    }
}
