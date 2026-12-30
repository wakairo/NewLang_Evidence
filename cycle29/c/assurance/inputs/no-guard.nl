fn unrelated() -> u8 { u8(1) }
export(c) fn sample(nonnull xs: span<read,u8>, nonnull ys: span<read,u8>, i: usize) -> u8 {
    if (true) { read(element(xs, i)) } else { u8(0) }
}
