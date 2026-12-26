struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn work(p: Pair) -> unit {
    let Pair { a, b } = p;
    release_heap(a);
    release_heap(b);
    release_heap(a);
    unit
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(4)) {
                None => { release_heap(a) },
                Some(b) => {
                    work(Pair { a: a, b: b })
                },
            }
        },
    }
}
