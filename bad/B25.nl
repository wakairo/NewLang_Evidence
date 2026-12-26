fn work(d: HeapArray<u8>, x: u8) -> usize {
    let n = loan_read(d) { |r|
        let s = array_span(r);
        release_heap(d);
        len(s)
    };
    n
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
