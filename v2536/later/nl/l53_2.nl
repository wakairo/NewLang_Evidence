// 誤りは、Cの xmlRealloc(buf, size) に残る（この関数は、直す前と直した後で同じ）。max+1は「長すぎる」
export(c) fn grow(n: usize, size: usize, max: usize) -> usize {
    assert(size <= usize(1000000000)); assert(max <= usize(1000000000));
    if (n < size) { let left = size - n; if (left > usize(1)) { return usize(0); } else { unit } } else { unit };
    if (size >= max) { return max + usize(1); } else { unit };
    let more = size + usize(1);
    let half = more / usize(2);
    let bigger = size + half;
    if (bigger > max) { max } else { bigger }
}
export(c) fn add(nonnull buf: span<write,u8>, n: usize, c: u8) -> unit { let size = len(buf); assert(n < size); store(element(buf, n), c) }
