fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    let a = Option<HeapArray<u16>>::Some(d);
    match a {
        None => { false },
        Some(w) => {
            release_heap(w);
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
