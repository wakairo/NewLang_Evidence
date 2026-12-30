struct Two { a: HeapArray<u8>, b: HeapArray<u8> }
fn keep(t: Two, first: bool) -> HeapArray<u8> { let Two { a, b } = t; if (first) { release_heap(b); a } else { release_heap(a); b } }
fn main() -> unit {
    match try_heap_array<u8>(usize(9)) { None => { unit }, Some(a) => {
        match try_heap_array<u8>(usize(3)) { None => { release_heap(a) }, Some(b) => {
            let k = keep(Two { a: a, b: b }, true);
            let x = loan_read(k) { |r| let s = array_span(r); read(element(s, usize(6))) };
            release_heap(k)
        }, } }, }
}
