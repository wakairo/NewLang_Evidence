fn hash(s: span<read,u8>, seed: m32) -> m32 {
    loop (i = usize(0), h = seed) {
        if (i < len(s)) {
            let v = m32(usize(read(element(s, i))));
            let mixed = h * m32(16777619);
            continue(i + usize(1), mixed + v);
        } else { return h; }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let h = hash(s, m32(2166136261));
    let g = m32(0) - h;
    let back = h + g;
    if (back == m32(0)) { usize(h - m32(usize(x))) } else { usize(0) }
}
