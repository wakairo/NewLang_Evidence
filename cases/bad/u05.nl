fn run(a: HeapArray<u8>, b: HeapArray<u8>, first: bool) -> usize {
    let got = if (first) { release_heap(b); a } else { release_heap(a); b };
    let n = loan_read(a) { |r| len(array_span(r)) };
    release_heap(got);
    n
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(3)) {
                None => { release_heap(a) },
                Some(b) => { let n = run(a, b, false); assert(n == usize(2)); },
            }
        },
    }
}
