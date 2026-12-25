export(c) fn total_into(nonnull items: span<read,u32>, nonnull out: ref<write,u32>) -> usize {
    store(out, u32(77));
    len(items)
}

export(c) fn split_into(nonnull low: ref<write,u32>, nonnull high: ref<write,u32>, x: u32) -> unit {
    store(low, x % u32(1000));
    store(high, x / u32(1000));
}

export(c) fn seal(nonnull tag: ref<write,Array<u32,2>>, nonnull items: span<read,u32>) -> usize {
    let t = array_span(tag);
    store(element(t, usize(1)), u32(88));
    len(items)
}

export(c) fn mirror(nonnull from: ref<read,u32>, nonnull to: ref<write,u32>) -> unit {
    store(to, read(from));
}
