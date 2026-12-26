struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn work(p: Pair) -> unit {
    let Pair { a, b } = p;
    release_heap(a);
    release_heap(b);
    release_heap(a);
    unit
}
fn main() -> unit { unit }
