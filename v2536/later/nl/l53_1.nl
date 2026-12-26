// 確保のやり直しはCに残る。grow は新しい大きさ、0なら今のままで足りる
export(c) fn grow(n: usize, size: usize) -> usize {
    assert(size <= usize(1000000000));
    if (n < size) { let left = size - n; if (left > usize(1)) { usize(0) } else { size * usize(2) } } else { size * usize(2) }
}
export(c) fn add(nonnull buf: span<write,u8>, n: usize, c: u8, max: usize) -> bool {
    let size = len(buf); assert(n < size);
    store(element(buf, n), c);
    n < max
}
