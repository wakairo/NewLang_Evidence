// Run-length coding: pairs of count and byte.
fn run_at(s: span<read,u8>, at: usize) -> usize {
    if (at >= len(s)) { return usize(0); } else { unit };
    let c = read(element(s, at));
    loop (n = usize(1)) {
        if (n >= usize(255)) { return n; } else { unit };
        let left = len(s) - at;
        if (n >= left) { return n; } else { unit };
        if (read(element(s, at + n)) == c) { continue(n + usize(1)); } else { return n; }
    }
}
export(c) fn rle_encode(nonnull s: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> bool {
    loop (i = usize(0), o = usize(0)) {
        if (i >= len(s)) { store(used, o); return true; } else { unit };
        let n = run_at(s, i);
        if (n == usize(0) || n > usize(255)) { return false; } else { unit };
        if (n > { len(s) - i }) { return false; } else { unit };
        if (o >= len(out)) { return false; } else { unit };
        if ({ len(out) - o } < usize(2)) { return false; } else { unit };
        store(element(out, o), u8(n));
        store(element(out, o + usize(1)), read(element(s, i)));
        continue(i + n, o + usize(2));
    }
}
export(c) fn rle_decode(nonnull s: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> bool {
    loop (i = usize(0), o = usize(0)) {
        if (i >= len(s)) { store(used, o); return true; } else { unit };
        if ({ len(s) - i } < usize(2)) { return false; } else { unit };
        let n = usize(read(element(s, i)));
        let c = read(element(s, i + usize(1)));
        if (n == usize(0) || o > len(out)) { return false; } else { unit };
        if (n > { len(out) - o }) { return false; } else { unit };
        loop (k = usize(0)) {
            if (k >= n) { break unit; } else { unit };
            store(element(out, o + k), c);
            continue(k + usize(1));
        };
        continue(i + usize(2), o + n);
    }
}
