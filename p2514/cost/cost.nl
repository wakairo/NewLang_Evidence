export(c) fn mix4(nonnull a: ref<read,u32>, nonnull b: ref<read,u64>, nonnull c: span<read,u16>, nonnull out: ref<write,u64>) -> bool {
    if (usize(2) < len(c)) { if (read(a) == u32(1)) { store(out, read(b)); true } else { store(out, u64(3)); true } } else { false }
}
export(c) fn is_seven(x: u32) -> bool { x == u32(7) }
