fn put(out: span<write,u8>, at: usize, s: span<read,u8>) -> usize {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (at < len(out)) {
                let room = len(out) - at;
                if (i < usize(64)) {
                    let more = i + usize(1); if (more <= usize(64)) { store(element(out, at + i), read(element(s, i))); continue(more); } else { return at + i; }
                } else { return at; }
            } else { return at; }
        } else { if (at <= len(out)) { let left = len(out) - at; if (i <= left) { return at + i; } else { return at; } } else { return at; } }
    }
}
export(c) fn add_backend(nonnull out: span<write,u8>, at: usize, nonnull cstr name: span<read,u8>, paren: bool) -> usize {
    let sp = Array<u8,1>{u8(32)}; let op = Array<u8,1>{u8(40)}; let cl = Array<u8,1>{u8(41)};
    let a = if (at == usize(0)) { at } else { loan_read(sp) { |x| put(out, at, array_span(x)) } };
    let b = if (paren) { loan_read(op) { |x| put(out, a, array_span(x)) } } else { a };
    let c = put(out, b, name);
    let d = if (paren) { loan_read(cl) { |x| put(out, c, array_span(x)) } } else { c };
    if (d < len(out)) { store(element(out, d), u8(0)) } else { unit };
    d
}
