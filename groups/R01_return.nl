fn work(s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { return i; } else { continue(i + usize(1)); }
        } else { return len(s); }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(s, x)
}
