struct Text { buf: HeapArray<u8>, used: usize }
fn put(out: span<write,u8>, used: ref<write,usize>, c: u8) -> bool {
    let at = read(used);
    if (at < len(out)) { store(element(out, at), c); store(used, at + usize(1)); true } else { false }
}
fn hex(v: u8) -> u8 {
    let t = Array<u8,16>{u8(48), u8(49), u8(50), u8(51), u8(52), u8(53), u8(54), u8(55), u8(56), u8(57), u8(97), u8(98), u8(99), u8(100), u8(101), u8(102)};
    let i = usize(v % u8(16));
    loan_read(t) { |r| let s = array_span(r); read(element(s, i)) }
}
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
fn quote(s: span<read,u8>) -> Option<Text> {
    let out = match try_heap_array<u8>(usize(2047)) { None => { return Option<Text>::None; }, Some(x) => { x }, };
    let used = usize(0);
    let fits = loan_write(out) { |w| loan_write(used) { |u| quote_into(s, array_span(w), u) } };
    if (fits) { Option<Text>::Some(Text { buf: out, used: used }) } else { release_heap(out); Option<Text>::None }
}
