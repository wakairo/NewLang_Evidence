fn skip_cr(b: span<read,u8>, from: usize) -> Step {
    let n = len(b);
    if (from > n) { return Step::Partial; } else { unit };
    let stop = loop (left = n - from) {
        if (left == usize(0)) { break n; } else { unit };
        assert(left <= n);
        let at = n - left;
        if (read(element(b, at)) == u8(13)) { continue(left - usize(1)); } else { break at; }
    };
    if (stop == n) { Step::Partial } else { Step::At(stop) }
}
