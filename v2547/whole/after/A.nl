fn get2(d: span<write,u8>, i: usize) -> usize {
    let n = len(d); assert(n <= usize(65536)); assert(n >= usize(2)); let last = n - usize(2); assert(i <= last);
    let hi = usize(read(element(d, i))); let lo = usize(read(element(d, i + usize(1))));
    let up = hi * usize(256);
    up + lo
}
fn put2(d: span<write,u8>, i: usize, v: usize) -> unit {
    let n = len(d); assert(n <= usize(65536)); assert(n >= usize(2)); let last = n - usize(2); assert(i <= last); assert(v <= usize(65535));
    store(element(d, i), u8(v / usize(256))); store(element(d, i + usize(1)), u8(v % usize(256)))
}
fn place(data: span<write,u8>, src: span<read,u8>, slot: usize, pc: usize, size: usize, end: usize, first: usize) -> usize {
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
fn slide(d: span<write,u8>, to: usize, from: usize, n: usize) -> unit {
    let size = len(d);
    assert(size <= usize(65536)); assert(n <= size); let room = size - n; assert(to <= room); assert(from <= room);
    loop (k = n) {
        if (k > usize(0)) {
            let i = k - usize(1);
            let c = read(element(d, from + i));
            store(element(d, to + i), c);
            continue(i);
        } else { break unit; }
    }
}
fn fast(d: span<write,u8>, hdr: usize, cells: usize, count: usize, first: usize, max_frag: usize) -> usize {
    let usable = len(d);
    assert(usable <= usize(65536)); assert(usable >= usize(512)); assert(hdr <= usize(100)); assert(cells <= usize(200)); assert(count <= usize(32768));
    let frag = usize(read(element(d, hdr + usize(7))));
    if (frag > max_frag) { return usize(1); } else { unit };
    let f = get2(d, hdr + usize(1));
    if (f == usize(0)) { return usize(1); } else { unit };
    let g = get2(d, f);
    let more = if (g == usize(0)) { false } else { let z = get2(d, g); z != usize(0) };
    if (more) { return usize(1); } else { unit };
    let sz = get2(d, f + usize(2));
    let top = get2(d, hdr + usize(5));
    let sz2 = if (g == usize(0)) { usize(0) } else {
        let e = f + sz; if (e > g) { return usize(0); } else { unit };
        let two = get2(d, g + usize(2));
        let a = f + sz;
        let to = a + two;
        slide(d, to, a, g - a);
        two
    };
    let all = sz + sz2;
    if (top < first) { return usize(0); } else { unit };
    if (top > f) { return usize(0); } else { unit };
    let cbrk = top + all;
    slide(d, cbrk, top, f - top);
    loop (i = usize(0)) {
        if (i < count) {
            let at = { let j = i * usize(2); cells + j };
            let pc = get2(d, at);
            if (pc < f) { put2(d, at, pc + all) } else { if (pc < g) { put2(d, at, pc + sz2) } else { unit } };
            continue(i + usize(1));
        } else { break unit; }
    };
    cbrk
}
struct Page { hdr: usize, cells: usize, count: usize }
// The size of the cell at `at`: its first two bytes.
fn cell_size(d: span<read,u8>, at: usize) -> usize {
    let n = len(d);
    if (n < usize(2)) { return usize(65536); } else { unit };
    let last = n - usize(2); if (at > last) { return usize(65536); } else { unit };
    let hi = usize(read(element(d, at))); let lo = usize(read(element(d, at + usize(1))));
    let up = hi * usize(256);
    up + lo
}
fn rebuild(d: span<write,u8>, temp: span<write,u8>, p: Page, first: usize) -> usize {
    let Page { hdr, cells, count } = p;
    let usable = len(d); let room = len(temp); assert(room == usable); assert(usable <= usize(65536)); assert(usable >= usize(512)); assert(cells <= usize(200)); assert(count <= usize(32768)); assert(first > usize(0));
    copy_elements(temp, d);
    loop (i = usize(0), end = usable) {
        if (i < count) {
            let at = { let j = i * usize(2); cells + j };
            let pc = get2(d, at);
            let most = usable - usize(4);
            if (pc > most) { return usize(0); } else { unit };
            let size = cell_size(temp, pc);
            if (size > usable) { return usize(0); } else { unit };
            let to = place(d, temp, at, pc, size, end, first);
            if (to == usize(0)) { return usize(0); } else { unit };
            continue(i + usize(1), to);
        } else { break end; }
    }
}
fn page_compact(d: span<write,u8>, temp: span<write,u8>, p: Page, max_frag: usize) -> bool {
    let Page { hdr, cells, count } = p;
    let usable = len(d); assert(usable <= usize(65536)); assert(usable >= usize(512)); assert(hdr <= usize(100)); assert(cells <= usize(200)); assert(count <= usize(32768));
    let first = { let j = count * usize(2); cells + j };
    let start = fast(d, hdr, cells, count, first, max_frag);
    if (start == usize(0)) { return false; } else { unit };
    let end = if (start > usize(1)) { start } else {
        let e = rebuild(d, temp, p, first);
        if (e == usize(0)) { return false; } else { unit };
        store(element(d, hdr + usize(7)), u8(0));
        e
    };
    put2(d, hdr + usize(1), usize(0)); put2(d, hdr + usize(5), end);
    if (end < first) { return false; } else { unit };
    if (end > usable) { return false; } else { unit };
    let gap = end - first;
    let g = subspan(d, first, gap);
    loop (i = usize(0)) { if (i < gap) { store(element(g, i), u8(0)); continue(i + usize(1)); } else { break unit; } };
    true
}
