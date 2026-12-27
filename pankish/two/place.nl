// The new file from the old one and a patch: 0 off len = copy from the old, 1 len bytes... =
// add from the patch. Every number is one byte. The result is its length, or None.
// Form 1: whole inputs, and places in them.
fn copy_old(old: span<read,u8>, patch: span<read,u8>, at: usize, out: span<write,u8>, to: usize) -> Option<usize> {
    if (at >= len(patch)) { return Option<usize>::None; } else { unit };
    if ({ len(patch) - at } < usize(2)) { return Option<usize>::None; } else { unit };
    let off = usize(read(element(patch, at)));
    let n = usize(read(element(patch, at + usize(1))));
    if (off > len(old) || to > len(out)) { return Option<usize>::None; } else { unit };
    if (n > { len(old) - off } || n > { len(out) - to }) { return Option<usize>::None; } else { unit };
    copy_elements(subspan(out, to, n), subspan(old, off, n));
    Option<usize>::Some(n)
}
fn add_new(old: span<read,u8>, patch: span<read,u8>, at: usize, out: span<write,u8>, to: usize) -> Option<usize> {
    if (at >= len(patch)) { return Option<usize>::None; } else { unit };
    let n = usize(read(element(patch, at)));
    let from = at + usize(1);
    if (n > { len(patch) - from } || to > len(out)) { return Option<usize>::None; } else { unit };
    if (n > { len(out) - to }) { return Option<usize>::None; } else { unit };
    copy_elements(subspan(out, to, n), subspan(patch, from, n));
    Option<usize>::Some(n)
}
export(c) fn apply_place(nonnull old: span<read,u8>, nonnull patch: span<read,u8>, nonnull out: span<write,u8>) -> i64 {
    loop (at = usize(0), to = usize(0)) {
        if (at >= len(patch)) { return i64(to); } else { unit };
        if (to > len(out)) { return i64(-1); } else { unit };
        let kind = read(element(patch, at));
        let body = at + usize(1);
        if (kind > u8(1)) { return i64(-1); } else { unit };
        let done = if (kind == u8(0)) { copy_old(old, patch, body, out, to) } else { add_new(old, patch, body, out, to) };
        let n = match done { None => { return i64(-1); }, Some(n) => { n }, };
        if (n > usize(255) || to > usize(1000000000)) { return i64(-1); } else { unit };
        let more = if (kind == u8(0)) { usize(3) } else { n + usize(2) };
        if (more > { len(patch) - at }) { return i64(-1); } else { unit };
        continue(at + more, to + n);
    }
}
