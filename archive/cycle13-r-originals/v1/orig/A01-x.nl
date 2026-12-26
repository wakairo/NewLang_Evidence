export(c) fn byte_sum(nonnull s: span<read,u8>) -> m32 {
    loop (i = usize(0), acc = m32(0)) {
        if (i < len(s)) {
            let x = read(element(s, i));
            continue(i + usize(1), acc + m32(x));
        } else {
            break acc;
        }
    }
}
