fn walk(next: span<write,usize>, start: usize, stop: usize) -> usize {
    loop (at = start) {
        if (at < len(next)) {
            if (read(element(next, at)) < len(next)) {
                store(element(next, at), stop);
                let step = read(element(next, at));
                let seen = read(element(next, step));
                if (seen == stop) { return at; } else { continue(seen); }
            } else { return at; }
        } else { return at; }
    }
}
