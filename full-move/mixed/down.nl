// The literal form, with one function moved to spans. The caller keeps addresses.
unchecked extern(c) fn rd8(at: usize) -> u8;
unchecked extern(c) fn wr8(at: usize, v: u8) -> unit;
unchecked extern(c) fn rd32(at: usize) -> u32;
unchecked extern(c) fn wr32(at: usize, v: u32) -> unit;
// The sheet of C between the two forms: it calls copy_word below.
unchecked extern(c) fn copy_word_at(to: usize, to_len: usize, from: usize, from_len: usize) -> unit;

export(c) fn copy_word(nonnull to: span<write,u8>, nonnull from: span<read,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(from)) {
            let n = len(to);
            assert(i < n);
            store(element(to, i), read(element(from, i)));
            continue(i + usize(1));
        } else { return unit; }
    }
}
fn next(p: usize) -> usize { assert(p < usize(9223372036854775807)); p + usize(1) }
fn skip_spaces(from: usize) -> usize {
    loop (p = from) { if (rd8(p) == u8(32)) { continue(next(p)); } else { return p; } }
}
fn skip_word(from: usize) -> usize {
    loop (p = from) {
        let c = rd8(p);
        if (c != u8(0) && c != u8(32)) { continue(next(p)); } else { return p; }
    }
}
fn count_word(w: usize, size: usize) -> unit {
    let n = rd32(w);
    assert(n < u32(4294967295));
    wr32(w, n + u32(1));
    assert(size <= usize(4294967295));
    let s = u32(size);
    assert(w < usize(9223372036854775807));
    if (s > rd32(w + usize(4))) { wr32(w + usize(4), s) } else { unit }
}
export(c) fn squeeze_down(to: usize, from: usize, w: usize) -> usize {
    loop (out = to, p = from) {
        if (rd8(p) != u8(0)) {
            let start = skip_spaces(p);
            let end = skip_word(start);
            if (end != start) {
                assert(end >= start);
                let size = end - start;
                copy_word_at(out, size, start, size);
                assert(out < usize(4611686018427387904));
                assert(size < usize(4611686018427387904));
                let o = out + size;
                count_word(w, size);
                wr8(o, u8(32));
                continue(next(o), end);
            } else { continue(out, end); }
        } else {
            wr8(out, u8(0));
            assert(out >= to);
            return out - to;
        }
    }
}
