// The same job as place.nl. Form 2: cut, and pass the piece.
// Puts piece at the start of room. False: no room.
fn put(room: span<write,u8>, piece: span<read,u8>) -> bool {
    if (len(piece) > len(room)) { return false; } else { unit };
    copy_elements(subspan(room, usize(0), len(piece)), piece);
    true
}
export(c) fn apply_cut(nonnull old: span<read,u8>, nonnull patch: span<read,u8>, nonnull out: span<write,u8>) -> i64 {
    loop (at = usize(0), to = usize(0)) {
        if (at >= len(patch)) { return i64(to); } else { unit };
        if (to > len(out) || to > usize(1000000000)) { return i64(-1); } else { unit };
        let rest = subspan(patch, at, len(patch) - at);
        let room = subspan(out, to, len(out) - to);
        let kind = read(element(rest, usize(0)));
        if (kind > u8(1) || len(rest) < usize(2)) { return i64(-1); } else { unit };
        let first = usize(read(element(rest, usize(1))));
        if (kind == u8(0)) {
            if (len(rest) < usize(3)) { return i64(-1); } else { unit };
            let n = usize(read(element(rest, usize(2))));
            if (first > len(old)) { return i64(-1); } else { unit };
            if (n > { len(old) - first }) { return i64(-1); } else { unit };
            if (put(room, subspan(old, first, n))) { continue(at + usize(3), to + n); } else { return i64(-1); }
        } else {
            if (first > { len(rest) - usize(2) }) { return i64(-1); } else { unit };
            if (put(room, subspan(rest, usize(2), first))) { continue({ at + usize(2) } + first, to + first); } else { return i64(-1); }
        }
    }
}
