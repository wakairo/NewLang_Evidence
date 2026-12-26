fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) == len(b)) {
        loop (i = usize(0)) {
            if (i < len(a) && i < len(b)) {
                if (read(element(a, i)) == read(element(b, i))) { continue(i + usize(1)); } else { return false; }
            } else { return true; }
        }
    } else { false }
}
export(c) fn kind(cstr name: Option<span<read,u8>>, nonnull cstr want: span<read,u8>, dflt: Option<u8>) -> u8 {
    match name {
        None => {
            match dflt {
                None => { u8(0) },
                Some(v) => { v },
            }
        },
        Some(n) => { if (same(n, want)) { u8(1) } else { u8(2) } },
    }
}
