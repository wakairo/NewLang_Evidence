fn put(p: ref<write,usize>, s: span<read,u8>) -> unit { if (read(p) < len(s)) { unit } else { store(p, usize(0)); unit } }
export(c) fn top(nonnull p: ref<write,usize>, nonnull s: span<read,u8>) -> u8 {
    if (usize(0) < len(s)) { put(p, s); read(element(s, read(p))) } else { u8(0) }
}
