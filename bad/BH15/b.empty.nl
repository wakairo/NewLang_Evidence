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
fn main() -> unit { unit }
