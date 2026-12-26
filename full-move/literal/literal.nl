// The same function with every address as a number. Pank proves nothing about the
// memory: four C helpers touch it. The asserts only say that addresses do not wrap.
unchecked extern(c) fn rd8(at: usize) -> u8;
unchecked extern(c) fn wr8(at: usize, v: u8) -> unit;
unchecked extern(c) fn rd32(at: usize) -> u32;
unchecked extern(c) fn wr32(at: usize, v: u32) -> unit;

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
fn copy_word(to: usize, from: usize, end: usize) -> usize {
    loop (out = to, p = from) {
        if (p < end) { wr8(out, rd8(p)); continue(next(out), next(p)); } else { return out; }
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
export(c) fn squeeze_pk(to: usize, from: usize, w: usize) -> usize {
    loop (out = to, p = from) {
        if (rd8(p) != u8(0)) {
            let start = skip_spaces(p);
            let end = skip_word(start);
            if (end != start) {
                let o = copy_word(out, start, end);
                assert(end >= start);
                count_word(w, end - start);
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
