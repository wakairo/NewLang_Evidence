fn count_matches(s: Option<span<read,u8>>, x: u8) -> usize {
    match s {
        None => { usize(0) },
        Some(t) => {
            let n = len(t);
            loop (i = usize(0), c = usize(0)) {
                if (i < n) {
                    if (read(element(t, i)) == x && c < n) {
                        continue(i + usize(1), c + usize(1));
                    } else {
                        continue(i + usize(1), c);
                    }
                } else {
                    break c;
                }
            }
        },
    }
}
fn relay_call(s: Option<span<read,u8>>, x: u8) -> usize {
    count_matches(s, x)
}
