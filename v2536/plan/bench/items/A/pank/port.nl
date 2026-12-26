// Rebuilding a page: puts one cell in front of `end`. Returns its new offset, or 0 if the page is damaged.
fn put2(d: span<write,u8>, i: usize, v: usize) -> unit {
    let n = len(d); assert(n <= usize(65536)); assert(n >= usize(2)); let last = n - usize(2); assert(i <= last); assert(v <= usize(65535));
    store(element(d, i), u8(v / usize(256))); store(element(d, i + usize(1)), u8(v % usize(256)))
}
export(c) fn place(nonnull data: span<write,u8>, nonnull src: span<read,u8>, slot: usize, pc: usize, size: usize, end: usize, first: usize) -> usize {
    let usable = len(data); let n = len(src);
    assert(usable <= usize(65536)); assert(n == usable); assert(size <= usize(65536)); assert(first > usize(0));
    if (pc < first) { return usize(0); } else { unit };
    if (pc >= usable) { return usize(0); } else { unit };
    let room = usable - pc;
    if (size > room) { return usize(0); } else { unit };
    if (size > end) { return usize(0); } else { unit };
    let to = end - size;
    if (to < first) { return usize(0); } else { unit };
    if (end > usable) { return usize(0); } else { unit };
    put2(data, slot, to);
    copy_elements(subspan(data, to, size), subspan(src, pc, size));
    to
}
