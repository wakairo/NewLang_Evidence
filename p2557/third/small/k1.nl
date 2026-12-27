fn make(n: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => { Option<HeapArray<u8>>::None },
        Some(v) => {
            loan_write(v) { |w| let s = array_span(w); if (len(s) > usize(0)) { store(element(s, usize(0)), u8(7)); } else { unit } };
            Option<HeapArray<u8>>::Some(v)
        },
    }
}
fn either(two: bool) -> Option<HeapArray<u8>> {
    if (two) { return make(usize(8)); } else { unit };
    make(usize(4))
}
fn first() -> u8 {
    match either(true) {
        None => { u8(7) },
        Some(v) => {
            let x = loan_read(v) { |r| read(element(array_span(r), usize(0))) };
            let y = loan_read(v) { |r| read(element(array_span(r), usize(3))) };
            release_heap(v);
            if (x > y) { x } else { x }
        },
    }
}
fn main() -> unit { let x = first(); assert(x == u8(7)); }
