export(c) fn align_words(nonnull witness: ref<write,u8>, nonnull items: span<read,u32>) -> usize {
    store(witness, u8(1));
    len(items)
}

export(c) fn align_value(nonnull witness: ref<write,u8>, value: Option<u64>) -> bool {
    store(witness, u8(1));
    match value {
        None => { false },
        Some(_) => { true },
    }
}

export(c) fn align_out(nonnull witness: ref<write,u8>, nonnull out: ref<write,i16>) -> unit {
    store(witness, u8(1));
    store(out, i16(-3));
}

export(c) fn align_block(nonnull witness: ref<write,u8>, nonnull block: ref<read,Array<u32,2>>) -> u32 {
    store(witness, u8(1));
    let b = array_span(block);
    read(element(b, usize(1)))
}
