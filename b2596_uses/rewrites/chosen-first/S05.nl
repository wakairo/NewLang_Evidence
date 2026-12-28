fn plain_field(line: span<read,u8>, start: usize) -> FieldRead {
    let n = len(line);
    let stop = loop (i = start) {
        if (i >= n) { break i; } else { };
        let b = read(element(line, i));
        if (b == u8(34)) { return FieldRead::Junk(i); } else { };
        if (b == u8(44)) { break i; } else { continue(i + usize(1)); }
    };
    assert(start <= stop);
    let last = stop >= n;
    let next = if (last) { stop } else { stop + usize(1) };
    FieldRead::Good(Field { start: start, size: stop - start, next: next, last: last })
}
fn after_quote(line: span<read,u8>, start: usize, close: usize) -> FieldRead {
    if (start > close) { return FieldRead::Unclosed; } else { };
    if (close >= len(line)) { return FieldRead::Unclosed; } else { };
    let left = len(line) - close;
    let last = left == usize(1);
    if (last) {
        return FieldRead::Good(Field { start: start, size: close - start, next: close + usize(1), last: true });
    } else { };
    if (read(element(line, close + usize(1))) != u8(44)) { return FieldRead::Junk(close + usize(1)); } else { };
    FieldRead::Good(Field { start: start, size: close - start, next: close + usize(2), last: false })
}
