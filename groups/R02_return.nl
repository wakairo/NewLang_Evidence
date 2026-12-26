fn work(start: u32) -> usize {
    loop (v = start, c = usize(1)) {
        if (v < u32(10)) { return c; } else {
            if (c < usize(20)) { continue(v / u32(10), c + usize(1)); } else { return c; }
        }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(u32(x) * u32(1000))
}
