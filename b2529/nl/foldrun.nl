export(c) fn fold_run(nonnull text: span<read,u8>, nonnull column: ref<write,usize>, width: usize) -> usize {
    let n = len(text); let start = read(column);
    loop (i = usize(0), at = start) {
        if (i < n) {
            let c = read(element(text, i));
            if (c >= u8(128)) { store(column, at); return i; } else { unit };
            if (c < u8(14)) { store(column, at); return i; } else { unit };
            if (at >= width) { store(column, at); return i; } else { unit };
            continue(i + usize(1), at + usize(1));
        } else { store(column, at); return n; }
    }
}
