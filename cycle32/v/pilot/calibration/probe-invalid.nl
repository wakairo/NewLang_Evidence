export(c) fn invalid_probe(nonnull s: span<read,u32>, index: usize) -> u32 {
    read(element(s, index))
}
