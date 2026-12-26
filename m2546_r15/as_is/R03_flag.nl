struct Stop { hit: bool, at: usize }
fn work(s: span<read,u8>, cap: u8) -> usize {
    let limit = i32(cap);
    let Stop { hit, at } = loop (i = usize(0), sum = i32(0)) {
        if (sum > limit) { break Stop { hit: true, at: i }; } else {
            if (i < len(s)) {
                let v = read(element(s, i));
                continue(i + usize(1), sum + i32(v));
            } else { break Stop { hit: false, at: usize(0) }; }
        }
    };
    if (hit) { at } else { len(s) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    work(s, x)
}
