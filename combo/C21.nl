extern(c) type Handle;
export(c) fn width(nonnull h: ref<read,Handle>, nonnull s: span<read,u8>) -> usize {
    len(s)
}
