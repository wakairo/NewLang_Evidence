export(c) fn text_copy(cstr src: Option<span<read,u8>>, nonnull dst: span<write,u8>) -> usize {
    match src {
        None => {
            if (usize(0) < len(dst)) { store(element(dst, usize(0)), u8(0)); } else { };
            usize(0)
        },
        Some(s) => {
            if (len(dst) == usize(0)) { return len(s); } else { };
            let room = len(dst) - usize(1);
            let end = loop (i = usize(0)) {
                if (i < room) {
                    if (i < len(s)) {
                        store(element(dst, i), read(element(s, i)));
                        continue(i + usize(1));
                    } else { break i; }
                } else { break room; }
            };
            store(element(dst, end), u8(0));
            len(s)
        },
    }
}
