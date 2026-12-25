export(c) fn marks(nonnull text: span<read,u8>, n: usize) -> usize {
    if (n > len(text)) { return usize(0); } else { unit };
    loop (i = usize(0), found = usize(0)) {
        if (i < n) {
            if (read(element(text, i)) == u8(37)) {
                let next = i + usize(1);
                if (next >= n) { return found; } else { unit };
                if (read(element(text, next)) == u8(98)) { continue(i + usize(2), found + usize(1)); } else { continue(i + usize(2), found); }
            } else { continue(i + usize(1), found); }
        } else { return found; }
    }
}
export(c) fn tail(nonnull d: span<write,u8>, nonnull s: span<read,u8>, n: usize) -> usize {
    if (n > len(d)) { return usize(0); } else { unit }; if (n > len(s)) { return usize(0); } else { unit };
    let k = loop (i = usize(0), m = n) { if (m > usize(0)) { if (read(element(s, m - usize(1))) == u8(0)) { continue(i + usize(1), m - usize(1)); } else { break m; } } else { break m; } };
    copy_elements(subspan(d, usize(0), k), subspan(s, usize(0), k)); k
}
