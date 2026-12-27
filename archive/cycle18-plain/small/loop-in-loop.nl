fn f(n: usize) -> unit {
    loop (i = usize(0)) {
        if (i >= n) { return unit; } else { unit };
        loop (j = usize(0)) {
            if (j >= n) { break unit; } else { unit };
            continue(j + usize(1));
        };
        continue(i + usize(1));
    }
}
