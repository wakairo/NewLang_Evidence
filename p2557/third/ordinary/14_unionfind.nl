struct Sets { parent: HeapArray<usize>, size: HeapArray<usize> }
fn root(p: span<write,usize>, x: usize) -> usize {
    loop (i = x, n = usize(0)) {
        if (i >= len(p) || n >= len(p)) { return i; } else { unit };
        let up = read(element(p, i));
        if (up == i || up >= len(p)) { return i; } else { unit };
        let above = read(element(p, up));
        store(element(p, i), above);
        continue(above, n + usize(1));
    }
}
fn join(s: ref<write,Sets>, a: usize, b: usize) -> bool {
    let p = array_span(s@parent);
    let z = array_span(s@size);
    let x = root(p, a);
    let y = root(p, b);
    if (x == y || x >= len(p) || y >= len(p) || x >= len(z) || y >= len(z)) { return false; } else { unit };
    let sx = read(element(z, x));
    let sy = read(element(z, y));
    if (sx > usize(1000000) || sy > usize(1000000)) { return false; } else { unit };
    if (sx < sy) {
        store(element(p, x), y);
        store(element(z, y), sx + sy);
    } else {
        store(element(p, y), x);
        store(element(z, x), sx + sy);
    };
    true
}
fn reset(s: ref<write,Sets>) -> unit {
    let p = array_span(s@parent);
    let z = array_span(s@size);
    loop (i = usize(0)) {
        if (i >= len(p) || i >= len(z)) { break unit; } else { unit };
        store(element(p, i), i);
        store(element(z, i), usize(1));
        continue(i + usize(1));
    }
}
fn create(n: usize) -> Option<Sets> {
    let p = match try_heap_array<usize>(n) { None => { return Option<Sets>::None; }, Some(h) => { h } };
    match try_heap_array<usize>(n) {
        None => { release_heap(p); Option<Sets>::None },
        Some(z) => {
            let s = Sets { parent: p, size: z };
            loan_write(s) { |w| reset(w) };
            Option<Sets>::Some(s)
        },
    }
}
fn main() -> unit {
    match create(usize(5)) {
        None => { unit },
        Some(s) => {
            let r = loan_write(s) { |w| join(w, usize(0), usize(1)); join(w, usize(1), usize(2)); join(w, usize(0), usize(2)) };
            let Sets { parent, size } = s;
            release_heap(parent);
            release_heap(size);
            let no = if (r) { false } else { true };
            assert(no);
        },
    }
}
