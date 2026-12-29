struct Ring { data: HeapArray<u16>, head: usize, used: usize }
fn room(r: ref<read,Ring>) -> usize { let s = array_span(r@data); len(s) }
fn reset(r: ref<write,Ring>) -> unit { store(r@head, usize(0)); store(r@used, usize(0)); }
fn step(r: ref<read,Ring>) -> usize { let n = room(r); let h = read(r@head); if (h < n && n - h > usize(1)) { h + usize(1) } else { usize(0) } }
fn push(r: ref<write,Ring>, x: u16) -> bool {
    let s = array_span(r@data);
    let at = read(r@head);
    if (at >= len(s)) { return false; } else { unit };
    let next = step(r);
    store(element(s, at), x);
    store(r@head, next);
    let u = read(r@used);
    if (u < len(s)) { store(r@used, u + usize(1)); } else { unit };
    true
}
fn all(r: ref<write,Ring>, in: span<read,u16>) -> usize {
    loop (i = usize(0)) {
        if (i >= len(in)) { return i; } else { unit };
        if (!push(r, read(element(in, i)))) { reset(r); return i; } else { unit };
        continue(i + usize(1));
    }
}
export(c) fn go(nonnull in: span<read,u16>, n: usize) -> u16 {
    match try_heap_array<u16>(n % usize(9)) {
        None => { u16(0) },
        Some(d) => {
            let ring = Ring { data: d, head: usize(0), used: usize(0) };
            let k = loan_write(ring) { |w| all(w, in) };
            let v = loan_read(ring) { |q| let s = array_span(q@data); let h = read(q@head); if (h < len(s) && k <= len(in)) { read(element(s, h)) } else { u16(1) } };
            let Ring { data, head, used } = ring;
            release_heap(data);
            v
        },
    }
}
