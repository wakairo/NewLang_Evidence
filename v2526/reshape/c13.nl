fn lower(c: u8) -> u8 { if (c >= u8(65)) { if (c <= u8(90)) { return c + u8(32); } else { unit } } else { unit }; c }
fn same(a: span<read,u8>, b: span<read,u8>, fold: bool) -> bool {
    if (len(a) != len(b)) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i < len(a)) {
            if (i < len(b)) {
                let x = read(element(a, i)); let y = read(element(b, i));
                let eq = if (fold) { lower(x) == lower(y) } else { x == y };
                if (eq) { continue(i + usize(1)); } else { return false; }
            } else { return false; }
        } else { return true; }
    }
}
fn same_box(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (same(a, b, false)) { return true; } else { unit };
    let inbox = Array<u8,5>{u8(73), u8(78), u8(66), u8(79), u8(88)};
    loan_read(inbox) { |x| let i = array_span(x); if (same(a, i, true)) { same(b, i, true) } else { false } }
}
// 0 append, 1 list, 2 fetch, 3 search, 4 select。validity は、両方にある時だけ比べた結果
export(c) fn imap_choose(cstr want: Option<span<read,u8>>, cstr open: Option<span<read,u8>>, validity_differs: bool, upload: bool, custom: bool, uid_or_index: bool, query: bool) -> u8 {
    let named = match want { None => { false }, Some(w) => { true }, };
    let selected = match want {
        None => { false },
        Some(w) => { match open { None => { false }, Some(o) => { if (validity_differs) { false } else { same_box(w, o) } }, } },
    };
    if (upload) { return u8(0); } else { unit };
    if (custom) {
        if (selected) { return u8(1); } else { unit };
        if (named) { u8(4) } else { u8(1) }
    } else {
        if (selected) {
            if (uid_or_index) { return u8(2); } else { unit };
            if (query) { u8(3) } else { u8(1) }
        } else {
            if (named) { if (uid_or_index || query) { u8(4) } else { u8(1) } } else { u8(1) }
        }
    }
}
