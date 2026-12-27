struct Piece { at: usize, size: usize }
fn find(s: span<read,u8>, from: usize, c: u8) -> usize {
    loop (i = from) {
        if (i >= len(s)) { return len(s); } else { unit };
        if (read(element(s, i)) == c) { return i; } else { continue(i + usize(1)); }
    }
}
fn trim(s: span<read,u8>, from: usize, to: usize) -> Piece {
    let a = loop (i = from) {
        if (i >= to || i >= len(s)) { break i; } else { unit };
        if (read(element(s, i)) == u8(32)) { continue(i + usize(1)); } else { break i; }
    };
    let b = loop (j = to) {
        if (j <= a) { break a; } else { unit };
        let k = j - usize(1);
        if (k >= len(s)) { break a; } else { unit };
        if (read(element(s, k)) == u8(32)) { continue(k); } else { break j; }
    };
    if (b < a) { Piece { at: a, size: usize(0) } } else { Piece { at: a, size: b - a } }
}
fn same(s: span<read,u8>, p: Piece, key: span<read,u8>) -> bool {
    if (p@size != len(key) || p@at > len(s)) { return false; } else { unit };
    if (p@size > { len(s) - p@at }) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i >= len(key) || i >= p@size) { return true; } else { unit };
        if (read(element(s, p@at + i)) == read(element(key, i))) { continue(i + usize(1)); } else { return false; }
    }
}
// Copies the value of the last line "key = value" to out. Lines with ';' first are skipped.
export(c) fn ini_get(nonnull s: span<read,u8>, nonnull key: span<read,u8>, nonnull out: span<write,u8>) -> i64 {
    let got = loop (i = usize(0), best = Option<Piece>::None) {
        if (i >= len(s)) { break best; } else { unit };
        let end = find(s, i, u8(10));
        if (end < i || end > len(s)) { break best; } else { unit };
        let next = if (end < len(s)) { end + usize(1) } else { end };
        if (read(element(s, i)) == u8(59)) { continue(next, best); } else { unit };
        let eq = find(s, i, u8(61));
        if (eq >= end) { if (next > i) { continue(next, best); } else { break best; } } else { unit };
        let name = trim(s, i, eq);
        if (same(s, name, key)) { continue(next, Option<Piece>::Some(trim(s, eq + usize(1), end))); } else { continue(next, best); }
    };
    match got {
        None => { i64(-1) },
        Some(p) => {
            if (p@at > len(s) || p@size > len(out)) { return i64(-2); } else { unit };
            if (p@size > { len(s) - p@at } || p@size > usize(1000000000)) { return i64(-2); } else { unit };
            copy_elements(subspan(out, usize(0), p@size), subspan(s, p@at, p@size));
            i64(p@size)
        },
    }
}
