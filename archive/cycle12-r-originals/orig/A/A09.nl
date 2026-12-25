export(c) fn fill_from(nonnull dst: span<write,u32>, value: Option<u32>, nonnull written: ref<write,usize>) -> unit {
    match value {
        None => { store(written, usize(0)) },
        Some(v) => {
            loop (i = usize(0)) {
                if (i < len(dst)) {
                    store(element(dst, i), v);
                    continue(i + usize(1));
                } else { break unit; }
            };
            store(written, len(dst))
        },
    }
}

export(c) fn echo_through(before: Option<usize>, nonnull out: ref<write,usize>) -> usize {
    store(out, usize(7));
    match before {
        None => { usize(0) },
        Some(v) => { v },
    }
}

export(c) fn mark_pair(nonnull items: span<read,u32>, nonnull mark: ref<write,u32>) -> usize {
    store(mark, u32(9));
    len(items)
}

export(c) fn same_value(nonnull left: ref<read,u32>, nonnull right: ref<read,u32>) -> bool {
    read(left) == read(right)
}
