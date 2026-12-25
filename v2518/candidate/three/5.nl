export(c) fn read_big_endian(nonnull text: span<read,u8>, nonnull out: ref<write,u64>) -> bool {
    store(out, u64(0));
    loop (i = usize(0), acc = u64(0)) {
        if (i < len(text)) {
            if (acc < u64(72057594037927936)) {
                let high = acc * u64(256);
                let low = u64(read(element(text, i)));
                let next = high + low;
                continue(i + usize(1), next);
            } else { return false; }
        } else { store(out, acc); return true; }
    }
}
