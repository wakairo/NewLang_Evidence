struct Text { buf: HeapArray<u8>, used: usize }
fn put(out: span<write,u8>, used: ref<write,usize>, c: u8) -> bool {
    let at = read(used);
    if (at < len(out)) { store(element(out, at), c); store(used, at + usize(1)); true } else { false }
}
fn hex(v: u8) -> u8 { if (v < u8(10)) { v + u8(48) } else { if (v < u8(16)) { v + u8(87) } else { u8(63) } } }
fn one(out: span<write,u8>, used: ref<write,usize>, c: u8) -> bool {
    if (c == u8(34) || c == u8(92)) {
        if (put(out, used, u8(92))) { put(out, used, c) } else { false }
    } else {
        if (c < u8(32) || c > u8(126)) {
            if (put(out, used, u8(37))) {
                if (put(out, used, hex(c / u8(16)))) { put(out, used, hex(c % u8(16))) } else { false }
            } else { false }
        } else { put(out, used, c) }
    }
}
fn quote_into(s: span<read,u8>, out: span<write,u8>, used: ref<write,usize>) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (one(out, used, read(element(s, i)))) { continue(i + usize(1)); } else { return false; }
        } else { return true; }
    }
}
fn width(c: u8) -> usize { if (c == u8(34) || c == u8(92)) { usize(2) } else { if (c < u8(32) || c > u8(126)) { usize(3) } else { usize(1) } } }
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), n = usize(0)) {
        if (i < len(s)) {
            if (n > usize(2047)) { break n; } else { unit };
            continue(i + usize(1), n + width(read(element(s, i))));
        } else { break n; }
    }
}
fn quote(s: span<read,u8>) -> Option<Text> {
    let size = total(s);
    if (size > usize(2047)) { return Option<Text>::None; } else { unit };
    let out = match try_heap_array<u8>(size) { None => { return Option<Text>::None; }, Some(x) => { x }, };
    let used = usize(0);
    let fits = loan_write(out) { |w| loan_write(used) { |u| quote_into(s, array_span(w), u) } };
    if (fits) { Option<Text>::Some(Text { buf: out, used: used }) } else { release_heap(out); Option<Text>::None }
}
