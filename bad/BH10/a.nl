struct Pair { a: HeapArray<u8>, b: HeapArray<u8> }
fn make(a: HeapArray<u8>, m: usize) -> Option<Pair> {
    let b = match try_heap_array<u8>(m) {
        None => { return Option<Pair>::None; },
        Some(x) => { x },
    };
    Option<Pair>::Some(Pair { a: a, b: b })
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match make(d, usize(3)) {
        None => { false },
        Some(p) => {
            let Pair { a, b } = p;
            release_heap(a);
            release_heap(b);
            true
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
