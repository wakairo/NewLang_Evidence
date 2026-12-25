export(c) fn end_of_bytes(nonnull witness: ref<write,u32>, nonnull items: span<read,u8>) -> usize {
    store(witness, u32(1));
    len(items)
}

export(c) fn end_of_words(nonnull witness: ref<write,u8>, nonnull items: span<write,u32>) -> usize {
    store(witness, u8(1));
    len(items)
}
