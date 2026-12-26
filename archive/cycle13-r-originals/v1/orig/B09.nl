struct Ring { cells: HeapArray<u8>, head: usize, tail: usize, count: usize }

fn step(at: usize, cap: usize) -> usize {
    if (at < cap) {
        let next = at + usize(1);
        if (next == cap) { usize(0) } else { next }
    } else {
        usize(0)
    }
}

fn ring_put(q: ref<write,Ring>, x: u8) -> bool {
    let cells = array_span(q@cells);
    let cap = len(cells);
    let count = read(q@count);
    let tail = read(q@tail);
    if (count < cap && tail < cap) {
        store(element(cells, tail), x);
        store(q@tail, step(tail, cap));
        store(q@count, count + usize(1));
        true
    } else {
        false
    }
}

fn ring_get(q: ref<write,Ring>, out: ref<write,u8>) -> bool {
    let cells = array_span(q@cells);
    let cap = len(cells);
    let count = read(q@count);
    let head = read(q@head);
    if (count > usize(0) && head < cap) {
        store(out, read(element(cells, head)));
        store(q@head, step(head, cap));
        store(q@count, count - usize(1));
        true
    } else {
        false
    }
}

fn ring_end(q: Ring) -> unit {
    let Ring { cells, head, tail, count } = q;
    release_heap(cells)
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => {
            let q = Ring { cells: b, head: usize(0), tail: usize(0), count: usize(0) };
            let out = u8(0);
            let p1 = loan_write(q) { |w| ring_put(w, u8(11)) };
            assert(p1);
            let p2 = loan_write(q) { |w| ring_put(w, u8(22)) };
            assert(p2);
            let p3 = loan_write(q) { |w| ring_put(w, u8(33)) };
            let p3n = if (p3) { u8(1) } else { u8(0) };
            assert(p3n == u8(0));
            let g1 = loan_write(q) { |w| loan_write(out) { |o| ring_get(w, o) } };
            assert(g1);
            let v1 = loan_read(out) { |r| read(r) };
            assert(v1 == u8(11));
            let p4 = loan_write(q) { |w| ring_put(w, u8(44)) };
            assert(p4);
            let g2 = loan_write(q) { |w| loan_write(out) { |o| ring_get(w, o) } };
            assert(g2);
            let v2 = loan_read(out) { |r| read(r) };
            assert(v2 == u8(22));
            let g3 = loan_write(q) { |w| loan_write(out) { |o| ring_get(w, o) } };
            assert(g3);
            let v3 = loan_read(out) { |r| read(r) };
            assert(v3 == u8(44));
            let g4 = loan_write(q) { |w| loan_write(out) { |o| ring_get(w, o) } };
            let g4n = if (g4) { u8(1) } else { u8(0) };
            assert(g4n == u8(0));
            ring_end(q)
        },
    }
}
