export(c) fn first(a: usize) -> usize {
    loop (j = usize(0), n = usize(1)) {
        if (j == usize(0)) { break n; } else { unit };
        continue(j / a, n + usize(1));
    }
}
