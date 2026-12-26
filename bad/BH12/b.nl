fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let s = loan_read(d) { |r|
        Option<HeapArray<u8>>::Some(d)
    };
    match s {
        None => { true },
        Some(h) => {
            release_heap(h);
            false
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
