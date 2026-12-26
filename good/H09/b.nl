fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
fn tag(n: usize) -> usize {
    if (n < usize(1000)) { n + usize(1000) } else { n }
}
sum Slot { Low(HeapArray<u8>), High(HeapArray<u8>), Gone, }
fn close_slot(s: Slot) -> usize {
    match s {
        Low(d) => { size_of(d) },
        High(d) => { tag(size_of(d)) },
        Gone => { usize(7) },
    }
}
fn route(d: HeapArray<u8>, how: u8) -> Slot {
    let s = if (how == u8(0)) { Slot::Low(d) } else {
        if (how == u8(1)) { Slot::High(d) } else {
            release_heap(d);
            Slot::Gone
        }
    };
    let t = s;
    t
}
export(c) fn go(n: usize, how: u8) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { close_slot(route(d, how)) },
    }
}
