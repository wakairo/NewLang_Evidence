fn work(s: span<read,u8>, x: u8) -> Option<usize> {
    let found = loop (i = usize(0), seen = false) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) {
                if (seen) { break Option<usize>::Some(i); } else { continue(i + usize(1), true); }
            } else { continue(i + usize(1), seen); }
        } else { break Option<usize>::None; }
    };
    found
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match work(s, x) {
        None => { usize(9999) },
        Some(i) => { i },
    }
}
