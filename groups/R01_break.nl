fn work(s: span<read,u8>, x: u8) -> usize {
    let at = loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { break i; } else { continue(i + usize(1)); }
        } else { break len(s); }
    };
    at
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(s, x)
}
