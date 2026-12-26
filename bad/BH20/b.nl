fn bad(d: HeapArray<u8>, ready: bool) -> usize {
    let s = Option<HeapArray<u8>>::Some(d);
    let n = loan_read(s) { |r|
        match r {
            None => { usize(0) },
            Some(h) => { len(array_span(h)) },
        }
    };
    match s {
        None => { n },
        Some(h) => {
            release_heap(h);
            n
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
