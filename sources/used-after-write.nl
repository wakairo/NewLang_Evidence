unchecked extern(c) fn fill(buf: span<write,u8>) -> unit;
fn make(buf: span<write,u8>) -> Option<HeapArray<u8>> {
    fill(buf);
    try_heap_array<u8>(usize(1))
}
fn forward(buf: span<write,u8>) -> Option<HeapArray<u8>> { make(buf) }
export(c) fn observe() -> u8 {
    match try_heap_array<u8>(usize(1)) {
        None => { u8(0) },
        Some(original) => {
            let observed = loan_write(original) { |w|
                let s = array_span(w);
                store(element(s, usize(0)), u8(1));
                match forward(s) {
                    None => { unit },
                    Some(result) => { release_heap(result) },
                };
                read(element(s, usize(0))) + u8(1)
            };
            release_heap(original);
            observed
        },
    }
}
