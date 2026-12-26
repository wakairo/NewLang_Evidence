fn bump(r: ref<write,u32>, by: u32) -> bool {
    let old = read(r);
    if (old <= u32(1000) && by <= u32(1000)) {
        store(r, old + by);
        true
    } else { false }
}
export(c) fn histogram(nonnull s: span<read,u8>, nonnull bins: ref<write,Array<u32,4>>) -> bool {
    let b = array_span(bins);
    loop (i = usize(0)) {
        if (i < len(s)) {
            let k = usize(read(element(s, i)) / u8(64));
            if (k < len(b)) {
                if (bump(element(b, k), u32(1))) { continue(i + usize(1)); } else { return false; }
            } else { return false; }
        } else { return true; }
    }
}
