export(c) fn note_span(nonnull witness: ref<write,u8>, nonnull items: span<read,u16>) -> usize {
    store(witness, u8(1));
    len(items)
}

export(c) fn note_out(nonnull witness: ref<write,u8>, nonnull items: span<write,u16>) -> usize {
    store(witness, u8(1));
    len(items)
}

export(c) fn note_ref(nonnull witness: ref<write,u8>, nonnull item: ref<read,u32>) -> u32 {
    store(witness, u8(1));
    read(item)
}

export(c) fn note_array(nonnull witness: ref<write,u8>, nonnull block: ref<write,Array<u32,2>>) -> unit {
    store(witness, u8(1));
    let b = array_span(block);
    store(element(b, usize(0)), u32(5));
}

export(c) fn note_text(nonnull witness: ref<write,u8>, nonnull cstr text: span<read,u8>) -> usize {
    store(witness, u8(1));
    len(text)
}
