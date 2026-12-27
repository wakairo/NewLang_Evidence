fn need(c: u8) -> Option<usize> {
    if (c < u8(128)) { return Option<usize>::Some(usize(0)); } else { unit };
    if (c < u8(194)) { return Option<usize>::None; } else { unit };
    if (c < u8(224)) { return Option<usize>::Some(usize(1)); } else { unit };
    if (c < u8(240)) { return Option<usize>::Some(usize(2)); } else { unit };
    if (c < u8(245)) { return Option<usize>::Some(usize(3)); } else { unit };
    Option<usize>::None
}
fn tail(c: u8) -> bool { c >= u8(128) && c < u8(192) }
fn second_ok(c: u8, d: u8) -> bool {
    if (c == u8(224)) { return d >= u8(160); } else { unit };
    if (c == u8(237)) { return d < u8(160); } else { unit };
    if (c == u8(240)) { return d >= u8(144); } else { unit };
    if (c == u8(244)) { return d < u8(144); } else { unit };
    true
}
// The number of characters, or nothing for bytes that are not UTF-8.
export(c) fn utf8_count(nonnull s: span<read,u8>) -> i64 {
    loop (i = usize(0), n = i64(0)) {
        if (i >= len(s)) { return n; } else { unit };
        if (n >= i64(9223372036854775807)) { return i64(-1); } else { unit };
        let c = read(element(s, i));
        match need(c) {
            None => { return i64(-1); },
            Some(k) => {
                if (k >= { len(s) - i }) { return i64(-1); } else { unit };
                if (k > usize(0)) {
                    if (second_ok(c, read(element(s, i + usize(1))))) { unit } else { return i64(-1); };
                    let good = loop (j = usize(1)) {
                        if (j > k) { break true; } else { unit };
                        if (tail(read(element(s, i + j)))) { continue(j + usize(1)); } else { break false; }
                    };
                    if (good) { unit } else { return i64(-1); };
                } else { unit };
                let next = i + k;
                continue(next + usize(1), n + i64(1));
            },
        }
    }
}
