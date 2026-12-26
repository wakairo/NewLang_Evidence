fn work(d: HeapArray<u8>, x: u8) -> usize {
    let o = Option<HeapArray<u8>>::Some(d);
    let first = match o {
        None => { usize(0) },
        Some(e) => {
            release_heap(e);
            usize(x)
        },
    };
    match o {
        None => { first },
        Some(e) => {
            release_heap(e);
            usize(2)
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(d) => {
            let r = work(d, u8(7));
            unit
        },
    }
}
