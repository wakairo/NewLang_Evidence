fn sum8(s: span<read,u8>) -> u32 {
    loop (i = usize(0), acc = u32(0)) {
        if (i < len(s)) {
            let x = u32(read(element(s, i)));
            if (acc < u32(4000000000)) { continue(i + usize(1), acc + x); } else { return acc; }
        } else { return acc; }
    }
}
fn fill(s: span<write,u8>, k: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) { store(element(s, i), k); continue(i + usize(1)); } else { return unit; }
    }
}
fn eat(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| sum8(array_span(r)) };
    release_heap(d);
    t
}
fn make(n: usize, k: u8) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| fill(array_span(w), k) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
export(c) fn go(n: usize, k: u8) -> u32 {
    match make(n, k) {
        None => { u32(4294967295) },
        Some(d) => { eat(d) },
    }
}
