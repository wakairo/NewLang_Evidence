fn work(d: HeapArray<u8>, x: u8) -> usize {
    let e = d;
    release_heap(e);
    release_heap(d);
    usize(x)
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
