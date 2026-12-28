export(c) fn go(nonnull m: span<write,u32>, w: usize, h: usize) -> u32 {
    if (w == usize(0) || w > usize(64) || h > usize(64)) { return u32(0); } else { unit };
    if (len(m) < w * h) { return u32(1); } else { unit };
    let row = loop (y = usize(0), best = usize(0)) {
        if (y >= h) { break best; } else { unit };
        loop (x = usize(0)) {
            if (x >= w) { break unit; } else { unit };
            let at = y * w + x;
            let left = if (x > usize(0)) { read(element(m, at - usize(1))) } else { u32(0) };
            if (left < u32(1000)) { store(element(m, at), left + u32(1)); } else { unit };
            continue(x + usize(1));
        };
        continue(y + usize(1), y);
    };
    if (row < h) { read(element(m, row * w)) } else { u32(2) }
}
