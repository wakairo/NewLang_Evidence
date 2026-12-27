export(c) fn f(nonnull s: span<write,u8>, n: usize, m: usize) -> usize {
    loop (i = usize(0)) {
        if (i >= len(s)) { return i; } else { unit };
        let r = loop (k = usize(0), c = n) {
            if (k >= len(s)) { break usize(1); } else { unit };
            if (c <= len(s)) { return usize(0); } else { unit };
            if (k <= i) { break i; } else { unit };
            continue(k + usize(1), c + usize(1));
        };
        continue(i + r);
    }
}
