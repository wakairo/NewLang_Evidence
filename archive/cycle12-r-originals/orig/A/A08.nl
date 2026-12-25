export(c) fn copy_forward(nonnull dst: span<write,u8>, nonnull src: span<read,u8>) -> usize {
    loop (i = usize(0)) {
        if (i < len(src)) {
            if (i < len(dst)) {
                store(element(dst, i), read(element(src, i)));
                continue(i + usize(1));
            } else { return i; }
        } else { return i; }
    }
}

export(c) fn add_into(nonnull total: span<write,m32>, nonnull part: span<read,m32>) -> bool {
    if (len(total) == len(part)) { } else { return false; };
    loop (i = usize(0)) {
        if (i < len(total)) {
            if (i < len(part)) {
                let sum = read(element(total, i)) + read(element(part, i));
                store(element(total, i), sum);
                continue(i + usize(1));
            } else { return true; }
        } else { return true; }
    }
}
