fn put(out: span<write,u8>, used: ref<write,usize>, c: u8) -> bool {
    let at = read(used);
    if (at < len(out)) { store(element(out, at), c); store(used, at + usize(1)); true } else { false }
}
fn one(out: span<write,u8>, used: ref<write,usize>, c: u8) -> bool {
    if (c == u8(34) || c == u8(92)) {
        if (put(out, used, u8(92))) { put(out, used, c) } else { false }
    } else {
        put(out, used, c)
    }
}
export(c) fn quote_into(nonnull cstr s: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> bool {
    store(used, usize(0));
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (one(out, used, read(element(s, i)))) { continue(i + usize(1)); } else { return false; }
        } else { return true; }
    }
}
