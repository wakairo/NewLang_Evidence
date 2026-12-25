fn extra(x: u8) -> usize {
    if (x == u8(38)) { usize(5) } else { if (x == u8(60)) { usize(4) } else { if (x == u8(62)) { usize(4) } else {
    if (x == u8(34)) { usize(6) } else { if (x == u8(32)) { usize(5) } else { usize(1) } } } } }
}

export(c) fn quoted_size(nonnull cstr s: span<read,u8>, nonnull out: ref<write,usize>) -> bool {
    store(out, usize(0));
    loop (i = usize(0), n = usize(1)) {
        if (i < len(s)) {
            if (n < usize(9000000000000000000)) {
                let k = extra(read(element(s, i)));
                continue(i + usize(1), n + k);
            } else { return false; }
        } else { store(out, n); return true; }
    }
}
