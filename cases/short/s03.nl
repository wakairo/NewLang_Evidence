fn mark(d: HeapArray<u8>) -> HeapArray<u8> {
    loan_write(d) { |w|
        let s = array_span(w);
        if (usize(0) < len(s)) {
            let v = read(element(s, usize(0)));
            if (v < u8(200)) { store(element(s, usize(0)), v + u8(1)) } else { unit }
        } else { unit }
    };
    d
}
fn two(d: HeapArray<u8>) -> HeapArray<u8> { mark(mark(d)) }
fn four(d: HeapArray<u8>) -> HeapArray<u8> { two(two(d)) }
fn eight(d: HeapArray<u8>) -> HeapArray<u8> { four(four(d)) }
fn sixteen(d: HeapArray<u8>) -> HeapArray<u8> { eight(eight(d)) }
fn main() -> unit {
    match try_heap_array<u8>(usize(3)) {
        None => { unit },
        Some(b) => {
            let d = sixteen(sixteen(b));
            let v = loan_read(d) { |r| read(element(array_span(r), usize(0))) };
            release_heap(d);
            assert(v == u8(32));
        },
    }
}
