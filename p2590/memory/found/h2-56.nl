struct Row { ok: bool, kind: u8, from: usize, line: usize }
fn word(in: span<read,u8>, s: usize, n: usize, k: u8) -> bool {
    if (s > len(in) || n > len(in) - s) { return false; } else { unit };
    if (k == u8(1)) { return n == usize(3) && read(element(in, s + usize(0))) == u8(114) && read(element(in, s + usize(1))) == u8(101) && read(element(in, s + usize(2))) == u8(100); } else { unit };
    if (k == u8(2)) { return n == usize(3) && read(element(in, s + usize(0))) == u8(98) && read(element(in, s + usize(1))) == u8(108) && read(element(in, s + usize(2))) == u8(117); } else { unit };
    if (k == u8(3)) { return n == usize(5) && read(element(in, s + usize(0))) == u8(103) && read(element(in, s + usize(1))) == u8(114) && read(element(in, s + usize(2))) == u8(101) && read(element(in, s + usize(3))) == u8(101) && read(element(in, s + usize(4))) == u8(110); } else { unit };
    if (k == u8(4)) { return n == usize(4) && read(element(in, s + usize(0))) == u8(98) && read(element(in, s + usize(1))) == u8(108) && read(element(in, s + usize(2))) == u8(97) && read(element(in, s + usize(3))) == u8(99); } else { unit };
    false
}
fn color(in: span<read,u8>, s: usize, n: usize) -> u8 {
    if (word(in, s, n, u8(1))) { return u8(1); } else { unit };
    if (word(in, s, n, u8(2))) { return u8(2); } else { unit };
    if (word(in, s, n, u8(3))) { return u8(3); } else { unit };
    if (word(in, s, n, u8(4))) { return u8(4); } else { unit };
    u8(0)
}
fn row(in: span<read,u8>, from: usize, to: usize, line: usize) -> Row {
    if (from >= to || to > len(in)) { return Row { ok: false, kind: u8(0), from: from, line: line }; } else { unit };
    let k = color(in, from, to - from);
    if (k == u8(0)) { return Row { ok: false, kind: u8(0), from: from, line: line }; } else { unit };
    Row { ok: true, kind: k, from: from, line: line }
}
export(c) fn count(nonnull in: span<read,u8>) -> usize {
    loop (from = usize(0), at = usize(0), depth = usize(1), seen = usize(1), line = usize(0)) {
        if (at >= len(in)) { return depth; } else { unit };
        if (read(element(in, at)) != u8(10)) { continue(from, at + usize(1), depth, seen, line); } else { unit };
        if (at == from) { return depth; } else { unit };
        let r = row(in, from, at, depth);
        if (!r@ok) { return depth; } else { unit };
        let k = r@kind;
        let a1 = at >= len(in); let b1 = at + usize(1) > len(in); if (a1 && b1) { return depth; } else { unit }; let z1 = if (a1) { read(element(in, at)) } else { read(element(in, at)) }; if (z1 == u8(7)) { return depth; } else { unit };
        let q0 = if (at <= len(in)) { len(in) - at } else { usize(0) }; if (q0 > usize(0)) { if (read(element(in, at)) == u8(9)) { return depth; } else { unit }; } else { unit };
        if (k == u8(2)) { if (depth == usize(0)) { return depth; } else { unit }; if (depth > at) { return depth; } else { unit }; continue(at + usize(1), at + usize(1), depth - usize(1), seen + usize(1), line); } else { unit };
        continue(at + usize(1), at + usize(1), depth, seen + usize(1), line);
    }
}
