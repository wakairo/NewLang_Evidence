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
// 1つのセルを後ろへ詰める。戻りは新しい場所、0なら壊れたページ。大きさはCが調べて渡す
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
// 後ろから1つずつ写す（memmoveの代わり）。from と to は重なってよい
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
// 空きが1つか2つの時。戻りは中身の先頭、0なら壊れたページ、1ならこの近道は使わない
export(c) fn fast(nonnull d: span<write,u8>, hdr: usize, cells: usize, count: usize, max_frag: usize) -> usize {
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
    assert(top <= f);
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
