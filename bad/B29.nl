fn put(s: span<write,u8>, i: usize, v: u8) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
}
fn work(d: HeapArray<u8>, x: u8) -> Option<HeapArray<u8>> {
    let o = loan_write(d) { |w|
        put(array_span(w), usize(0), x);
        Option<HeapArray<u8>>::Some(d)
    };
    return o;
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(d) => {
            match work(d, u8(7)) {
                None => { unit },
                Some(e) => { release_heap(e) },
            }
        },
    }
}
