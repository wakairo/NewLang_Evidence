struct Ct { freq: u16, len: u16 }

fn smaller(tree: ref<read,Array<Ct,16>>, n: usize, m: usize, depth: ref<read,Array<u8,16>>) -> bool {
    if (n >= usize(16)) { return false; } else { unit };
    if (m >= usize(16)) { return false; } else { unit };
    let t = array_span(tree);
    let d = array_span(depth);
    let a = read(element(t, n));
    let b = read(element(t, m));
    let Ct { freq, len } = a;
    let fa = freq;
    let fb = freq_of(b);
    if (fa < fb) { return true; } else { unit };
    if (fa == fb) { read(element(d, n)) <= read(element(d, m)) } else { false }
}

fn freq_of(c: Ct) -> u16 { let Ct { freq, len } = c; freq }

fn step(heap: ref<write,Array<usize,16>>, heap_len: usize, depth: ref<read,Array<u8,16>>, tree: ref<read,Array<Ct,16>>, k: usize, v: usize) -> usize {
    if (heap_len >= usize(16)) { return usize(0); } else { unit };
    if (k > usize(7)) { return usize(0); } else { unit };
    let h = array_span(heap);
    let left = k * usize(2);
    if (left > heap_len) { return usize(0); } else { unit };
    let right = left + usize(1);
    let l = read(element(h, left));
    let r = if (left < heap_len) { read(element(h, right)) } else { l };
    let take_right = if (left < heap_len) { smaller(tree, r, l, depth) } else { false };
    let w = if (take_right) { r } else { l };
    if (smaller(tree, v, w, depth)) { return usize(0); } else { unit };
    store(element(h, k), w);
    if (take_right) { right } else { left }
}

fn put(heap: ref<write,Array<usize,16>>, k: usize, v: usize) -> unit {
    if (k >= usize(16)) { return unit; } else { unit };
    store(element(array_span(heap), k), v)
}

fn get(heap: ref<read,Array<usize,16>>, k: usize) -> usize {
    if (k >= usize(16)) { return usize(0); } else { unit };
    read(element(array_span(heap), k))
}

fn pqdownheap(heap: ref<write,Array<usize,16>>, heap_len: usize, depth: ref<read,Array<u8,16>>, tree: ref<read,Array<Ct,16>>, start: usize) -> unit {
    let v = get(heap, start);
    loop (k = start) {
        let next = step(heap, heap_len, depth, tree, k, v);
        if (next == usize(0)) { put(heap, k, v); return unit; } else { continue(next); }
    }
}

fn main() -> unit {
    let d = Array<u8,16>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let z = Ct { freq: u16(9), len: u16(0) };
    let y = Ct { freq: u16(3), len: u16(0) };
    let x = Ct { freq: u16(5), len: u16(0) };
    let t = Array<Ct,16>{z, x, y, z, z, z, z, z, z, z, z, z, z, z, z, z};
    let h = Array<usize,16>{usize(0), usize(0), usize(1), usize(2), usize(3), usize(4), usize(5), usize(6), usize(0), usize(0), usize(0), usize(0), usize(0), usize(0), usize(0), usize(0)};
    loan_write(h) { |w| loan_read(d) { |p| loan_read(t) { |q| pqdownheap(w, usize(7), p, q, usize(1)) } } };
    let top = loan_read(h) { |r| read(element(array_span(r), usize(1))) };
    assert(top == usize(2));
    let moved = loan_read(h) { |r| read(element(array_span(r), usize(3))) };
    assert(moved == usize(0));
    unit
}
