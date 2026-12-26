struct Stop { hit: bool, at: usize }
fn work(s: span<read,u8>, x: u8) -> Option<usize> {
    let Stop { hit, at } = loop (i = usize(0), seen = false) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                if (seen) { break Stop { hit: true, at: i }; } else { continue(i + usize(1), true); }
            } else { continue(i + usize(1), seen); }
        } else { break Stop { hit: false, at: usize(0) }; }
    };
    if (hit) { Option<usize>::Some(at) } else { Option<usize>::None }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match work(s, x) {
        None => { usize(9999) },
        Some(i) => { i },
    }
}
