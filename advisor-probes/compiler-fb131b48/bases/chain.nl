struct Pile { data: HeapArray<u8>, used: usize, seen: usize }
fn grow(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(replace(p@data, big)); store(p@used, usize(0)); true },
    }
}
fn room(p: ref<read,Pile>) -> usize { let s = array_span(p@data); len(s) }
fn mark(p: ref<write,Pile>, n: usize) -> usize { store(p@seen, n); if (n < usize(9)) { n } else { usize(9) } }
fn push(p: ref<write,Pile>, x: u8) -> usize {
    let used = read(p@used);
    if (used >= room(p)) { if (!grow(p, usize(12))) { return usize(0); } else { unit } } else { unit };
    let at = read(p@used);
    let s = array_span(p@data);
    let m = mark(p, at);
    if (at >= len(s)) { return usize(0); } else { unit };
    store(element(s, at), x);
    store(p@used, at + usize(1));
    if (m < len(s)) { usize(read(element(s, m))) } else { m }
}
fn twice(p: ref<write,Pile>, x: u8) -> usize { let a = push(p, x); let b = push(p, u8(4)); if (a <= b) { a } else { b } }
export(c) fn go(nonnull t: span<read,u8>, n: usize) -> usize {
    match try_heap_array<u8>(n % usize(5)) {
        None => { usize(0) },
        Some(first) => {
            let q = Pile { data: first, used: usize(0), seen: usize(1) };
            let a = loan_write(q) { |w| twice(w, u8(1)) };
            let b = loan_write(q) { |w| twice(w, u8(6)) };
            let c = loan_read(q) { |r| let s = array_span(r@data); let u = read(r@seen); if (u < len(s)) { usize(read(element(s, u))) } else { a } };
            let Pile { data, used, seen } = q;
            release_heap(data);
            if (c < len(t)) { usize(read(element(t, c))) } else { b }
        },
    }
}
