struct Board { cells: HeapArray<bool>, wide: usize, high: usize }
fn alive(s: span<read,bool>, at: usize) -> u8 {
    if (at < len(s)) { if (read(element(s, at))) { u8(1) } else { u8(0) } } else { u8(0) }
}
fn cell(s: span<read,bool>, wide: usize, high: usize, x: usize, y: usize) -> u8 {
    if (x >= wide || y >= high || wide > usize(1000) || high > usize(1000)) { return u8(0); } else { unit };
    alive(s, { y * wide } + x)
}
fn neighbours(s: span<read,bool>, wide: usize, high: usize, x: usize, y: usize) -> u8 {
    loop (k = usize(0), n = u8(0)) {
        if (k >= usize(9) || n > u8(8)) { break n; } else { unit };
        let dx = k % usize(3);
        let dy = k / usize(3);
        if (k == usize(4) || { x == usize(0) && dx == usize(0) } || { y == usize(0) && dy == usize(0) }) {
            continue(k + usize(1), n);
        } else { unit };
        if (x > usize(1000) || y > usize(1000)) { break n; } else { unit };
        let cx = { x + dx } - usize(1);
        let cy = { y + dy } - usize(1);
        let one = cell(s, wide, high, cx, cy) == u8(1);
        continue(k + usize(1), if (one) { n + u8(1) } else { n });
    }
}
fn step(from: span<read,bool>, to: span<write,bool>, wide: usize, high: usize) -> unit {
    if (wide == usize(0)) { return unit; } else { unit };
    loop (i = usize(0)) {
        if (i >= len(to)) { break unit; } else { unit };
        let n = neighbours(from, wide, high, i % wide, i / wide);
        let was = alive(from, i) == u8(1);
        store(element(to, i), n == u8(3) || { was && n == u8(2) });
        continue(i + usize(1));
    }
}
fn main() -> unit {
    let a = Array<bool,9>{false, true, false, false, true, false, false, true, false};
    let b = Array<bool,9>{false, false, false, false, false, false, false, false, false};
    loan_read(a) { |r| loan_write(b) { |w| step(array_span(r), array_span(w), usize(3), usize(3)) } };
    let left = loan_read(b) { |r| read(element(array_span(r), usize(3))) };
    let top = loan_read(b) { |r| read(element(array_span(r), usize(1))) };
    assert(left);
    let gone = if (top) { false } else { true };
    assert(gone);
}
