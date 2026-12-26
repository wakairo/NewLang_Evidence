export(c) fn peel(nonnull kind: ref<read,u32>) -> u32 {
    let k = read(kind);
    if (k == u32(4)) { u32(1) } else { u32(3) }
}
