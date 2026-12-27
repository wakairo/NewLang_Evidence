// The same job as place.nl. Form 3: each input is a struct of its own type, which owns the
// bytes; the patch has its place inside.
struct Old { data: HeapArray<u8> }
struct Patch { data: HeapArray<u8>, at: usize }
fn next(patch: ref<write,Patch>) -> Option<usize> {
    let s = array_span(patch@data);
    let at = read(patch@at);
    if (at >= len(s)) { return Option<usize>::None; } else { unit };
    store(patch@at, at + usize(1));
    Option<usize>::Some(usize(read(element(s, at))))
}
fn put(room: span<write,u8>, piece: span<read,u8>) -> bool {
    if (len(piece) > len(room)) { return false; } else { unit };
    copy_elements(subspan(room, usize(0), len(piece)), piece);
    true
}
fn copy_old(old: ref<read,Old>, off: usize, n: usize, room: span<write,u8>) -> bool {
    let s = array_span(old@data);
    if (off > len(s)) { return false; } else { unit };
    if (n > { len(s) - off }) { return false; } else { unit };
    put(room, subspan(s, off, n))
}
fn add_new(patch: ref<write,Patch>, n: usize, room: span<write,u8>) -> bool {
    let s = array_span(patch@data);
    let at = read(patch@at);
    if (at > len(s)) { return false; } else { unit };
    if (n > { len(s) - at }) { return false; } else { unit };
    store(patch@at, at + n);
    put(room, subspan(array_span(patch@data), at, n))
}
fn apply(old: ref<read,Old>, patch: ref<write,Patch>, out: span<write,u8>) -> i64 {
    loop (to = usize(0)) {
        if (to > len(out) || to > usize(1000000000)) { return i64(-1); } else { unit };
        let room = subspan(out, to, len(out) - to);
        let kind = match next(patch) { None => { return i64(to); }, Some(k) => { k }, };
        if (kind > usize(1)) { return i64(-1); } else { unit };
        let first = match next(patch) { None => { return i64(-1); }, Some(k) => { k }, };
        if (first > usize(255)) { return i64(-1); } else { unit };
        if (kind == usize(0)) {
            let n = match next(patch) { None => { return i64(-1); }, Some(k) => { k }, };
            if (n > usize(255)) { return i64(-1); } else { unit };
            if (copy_old(old, first, n, room)) { continue(to + n); } else { return i64(-1); }
        } else { if (add_new(patch, first, room)) { continue(to + first); } else { return i64(-1); } }
    }
}
fn own(b: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(b)) { None => { Option<HeapArray<u8>>::None }, Some(h) => {
        loan_write(h) { |w| let s = array_span(w); if (len(s) == len(b)) { copy_elements(s, b) } else { unit } };
        Option<HeapArray<u8>>::Some(h)
    }, }
}
// Only C lends its bytes, so only this entry copies.
export(c) fn apply_owned(nonnull old: span<read,u8>, nonnull patch: span<read,u8>, nonnull out: span<write,u8>) -> i64 {
    let a = match own(old) { None => { return i64(-2); }, Some(h) => { h }, };
    let b = match own(patch) { None => { release_heap(a); return i64(-2); }, Some(h) => { h }, };
    let o = Old { data: a };
    let p = Patch { data: b, at: usize(0) };
    let r = loan_read(o) { |x| loan_write(p) { |y| apply(x, y, out) } };
    let Old { data } = o;
    release_heap(data);
    let Patch { data: d, at } = p;
    release_heap(d);
    r
}
