fn work(s: span<read,u8>, cap: u8) -> usize {
    let limit = i32(cap);
    loop (i = usize(0), sum = i32(0)) {
        if (sum > i32(255)) { return i; } else {
            if (i < len(s)) {
                let v = read(element(s, i));
                continue(i + usize(1), sum + i32(v));
            } else { return i; }
        }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(s, x)
}
