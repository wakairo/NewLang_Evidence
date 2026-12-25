export(c) fn size_of_bytes(nonnull witness: ref<write,u32>, nonnull items: span<read,u8>) -> usize {
    store(witness, u32(1));
    len(items)
}

export(c) fn size_of_words(nonnull witness: ref<write,u8>, nonnull items: span<read,u32>) -> usize {
    store(witness, u8(1));
    len(items)
}

export(c) fn size_of_maybe(nonnull witness: ref<write,u8>, items: Option<span<write,u64>>) -> usize {
    store(witness, u8(1));
    match items {
        None => { usize(0) },
        Some(s) => { len(s) },
    }
}
