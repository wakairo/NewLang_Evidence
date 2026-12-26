fn lower(c: u8) -> u8 { if (c >= u8(65)) { if (c <= u8(90)) { return c + u8(32); } else { unit } } else { unit }; c }
fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i < len(a)) {
            if (i < len(b)) {
                let x = read(element(a, i)); let y = read(element(b, i));
                let eq = if (x == y) { true } else { lower(x) == lower(y) };
                if (eq) { continue(i + usize(1)); } else { return false; }
            } else { return false; }
        } else { return true; }
    }
}
// 0 append, 1 list, 2 fetch, 3 search, 4 select
fn choose(want: Option<span<read,u8>>, open: Option<span<read,u8>>, validity_differs: bool, upload: bool, custom: bool, uid_or_index: bool, query: bool) -> u8 {
    let named = match want { None => { false }, Some(w) => { true }, };
    let selected = match want {
        None => { false },
        Some(w) => { match open { None => { false }, Some(o) => { if (validity_differs) { false } else { same(w, o) } }, } },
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
fn same_if_both(a: Option<span<read,u8>>, b: Option<span<read,u8>>) -> bool {
    match a { None => { true }, Some(x) => { match b { None => { true }, Some(y) => { same(x, y) }, } }, }
}
fn first_action(want: Option<span<read,u8>>, want_validity: Option<span<read,u8>>, open: Option<span<read,u8>>, open_validity: Option<span<read,u8>>, upload: bool, custom: bool, uid_or_index: bool, query: bool) -> u8 {
    let agree = same_if_both(want_validity, open_validity);
    let differs = if (agree) { false } else { true };
    choose(want, open, differs, upload, custom, uid_or_index, query)
}
