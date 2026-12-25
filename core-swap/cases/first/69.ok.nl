fn lower(c: u8) -> u8 {
    if (c >= u8(65)) { if (c <= u8(90)) { c + u8(32) } else { c } } else { c }
}
fn starts_no(s: span<read,u8>) -> bool {
    if (len(s) >= usize(2)) {
        if (read(element(s, usize(0))) == u8(110)) { read(element(s, usize(1))) == u8(111) } else { false }
    } else { false }
}
// The item at the start of s is t: same letters, then the end or a comma.
fn item_is(s: span<read,u8>, t: span<read,u8>) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let a = read(element(s, i));
            if (i < len(t)) {
                let b = read(element(t, i));
                if (lower(a) == lower(b)) { continue(i + usize(1)); } else { return false; }
            } else { return a == u8(44); }
        } else { return i == len(t); }
    }
}
fn next_item(s: span<read,u8>, from: usize) -> Option<usize> {
    loop (i = from) {
        if (i < len(s)) {
            if (read(element(s, i)) == u8(44)) { break Option<usize>::Some(i + usize(1)); } else { continue(i + usize(1)); }
        } else { break Option<usize>::None; }
    }
}
// What the item at p says about t: 0 nothing, 1 it is t, 2 it is "no" and t.
fn item_at(all: span<read,u8>, p: usize, t: span<read,u8>) -> u8 {
    if (p > len(all)) { return u8(0); } else { unit };
    let rest = subspan(all, p, len(all) - p);
    if (item_is(rest, t)) { return u8(1); } else { unit };
    if (len(rest) < usize(2)) { return u8(0); } else { unit };
    let named = subspan(rest, usize(2), len(rest) - usize(2));
    if (starts_no(rest)) { if (item_is(named, t)) { u8(2) } else { u8(0) } } else { u8(0) }
}
fn in_list(t: span<read,u8>, all: span<read,u8>) -> bool {
    let no = starts_no(all);
    let first = if (no) { usize(2) } else { usize(0) };
    loop (p = first) {
        let said = item_at(all, p, t);
        if (said == u8(2)) { return false; } else { unit };
        if (said == u8(1)) { return if (no) { false } else { true }; } else { unit };
        match next_item(all, p) { None => { return no; }, Some(q) => { continue(q); }, }
    }
}
fn match_fstype(ty: Option<span<read,u8>>, pattern: Option<span<read,u8>>) -> bool {
    match pattern {
        None => { match ty { None => { true }, Some(t) => { false }, } },
        Some(all) => {
            match ty {
                None => { in_list(subspan(all, usize(0), usize(0)), all) },
                Some(t) => { in_list(t, all) },
            }
        },
    }
}
fn main() -> unit {
    let a = Array<u8,2>{u8(110), u8(111)};
    let r = loan_read(a) { |x| match_fstype(Option<span<read,u8>>::Some(array_span(x)), Option<span<read,u8>>::Some(array_span(x))) };
    unit
}
