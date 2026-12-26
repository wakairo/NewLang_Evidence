struct Stop { hit: bool, at: usize }
fn work(s: span<read,u8>, x: u8) -> usize {
    let Stop { hit, at } = loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { break Stop { hit: true, at: i }; } else { continue(i + usize(1)); }
        } else { break Stop { hit: false, at: usize(0) }; }
    };
    if (hit) { at } else { len(s) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(s, x)
}
