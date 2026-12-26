fn view(s: span<read,u8>) -> Option<span<read,u8>> {
    Option<span<read,u8>>::Some(s)
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    release_heap(d);
    true
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
