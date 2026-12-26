fn work(start: u32) -> usize {
    loop (v = start, c = usize(1), done = false) {
        if (done) { break c; } else {
            if (v < u32(10)) { continue(v, c, true); } else {
                if (c < usize(20)) { continue(v / u32(10), c + usize(1), false); } else { continue(v, c, true); }
            }
        }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(u32(x) * u32(1000))
}
