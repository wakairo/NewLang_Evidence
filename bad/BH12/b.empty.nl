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
fn main() -> unit { unit }
