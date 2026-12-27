export(c) fn second(nonnull s: span<read,u8>) -> u8 {
    read(element(s, usize(1)))
}
