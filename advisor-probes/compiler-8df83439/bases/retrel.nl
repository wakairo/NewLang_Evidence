struct Cut { from: usize, to: usize }
fn skip(s: span<read,u8>, at: usize) -> usize { loop (i = at) { if (i >= len(s)) { return i; } else { unit }; if (read(element(s, i)) != u8(32)) { return i; } else { unit }; continue(i + usize(1)); } }
fn word(s: span<read,u8>, at: usize) -> Cut {
    if (at > len(s)) { return Cut { from: usize(0), to: usize(0) }; } else { unit };
    let a = skip(s, at);
    loop (j = a) { if (j >= len(s)) { return Cut { from: a, to: j }; } else { unit }; if (read(element(s, j)) == u8(32)) { return Cut { from: a, to: j }; } else { unit }; continue(j + usize(1)); }
}
export(c) fn go(nonnull s: span<read,u8>, nonnull out: span<write,u8>, w: u32) -> usize {
    let c = word(s, usize(w % u32(9)));
    if (c@from > c@to || c@to > len(s)) { return usize(0); } else { unit };
    let part = subspan(s, c@from, c@to - c@from);
    let n = if (len(part) < len(out)) { len(part) } else { len(out) };
    loop (i = usize(0)) { if (i >= n) { break unit; } else { unit }; store(element(out, n - usize(1) - i), read(element(part, i))); continue(i + usize(1)); };
    let d = word(s, c@to);
    if (d@to > d@from && d@to <= len(s)) { usize(read(element(s, d@to - usize(1)))) } else { n }
}
