fn unrelated() -> u8 { u8(1) }
export(c) fn sample(nonnull xs: span<read,u8>, nonnull ys: span<read,u8>, i: usize) -> u8 {
    if (i < len(xs)) { read(element(xs, i + usize(1))) } else { u8(0) }
}
