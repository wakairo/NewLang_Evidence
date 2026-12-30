sum Grown { Same(HeapArray<u8>), More(HeapArray<u8>), }
fn grow(old: HeapArray<u8>, want: usize) -> Grown {
    match try_heap_array<u8>(want) { None => { Grown::Same(old) }, Some(fresh) => { release_heap(old); Grown::More(fresh) }, }
}
fn main() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
match grow(a, usize(8)) { Same(d) => { release_heap(d) }, More(d) => { let x = loan_read(d) { |r| let s = array_span(r); read(element(s, usize(6))) }; release_heap(d) }, }
}, } }
